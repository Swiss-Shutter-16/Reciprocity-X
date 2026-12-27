"""Per-step tone response from a Highlight/Shadow RAF+JPEG sweep (X-T2).

Offline, read-only analysis of local files (never committed). For each sweep
frame the in-camera JPEG luma is read at fixed quantiles of the baseline raw
mosaic brightness, then a line is fitted against the displayed tone level.

    python -B -m tools.xt2_tone_step_response <dir> [out.json]

<dir> holds XT2FAR2{HTM2,HTM1,HTP0D,HTP1..HTP4,STM2,STM1,STP0D,STP1..STP4}.{RAF,JPG}.
Needs rawpy, numpy and Pillow. The sweep scene is a static still life, so the
raw mosaic is the same across frames and only the camera's tone processing differs.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

QUANTILES = (0.02, 0.1, 0.25, 0.5, 0.75, 0.9, 0.98)
LEVELS = (-2, -1, 0, 1, 2, 3, 4)
HIGHLIGHT = ("HTM2", "HTM1", "HTP0D", "HTP1", "HTP2", "HTP3", "HTP4")
SHADOW = ("STM2", "STM1", "STP0D", "STP1", "STP2", "STP3", "STP4")
BLOCK = 40


def slope(levels, values) -> float:
    """Least-squares slope of values against levels."""
    n = len(levels)
    mx = sum(levels) / n
    my = sum(values) / n
    num = sum((x - mx) * (y - my) for x, y in zip(levels, values))
    den = sum((x - mx) ** 2 for x in levels)
    return num / den


def _blocks(a, np):
    h, w = a.shape[0] // BLOCK, a.shape[1] // BLOCK
    return a[: h * BLOCK, : w * BLOCK].reshape(h, BLOCK, w, BLOCK).mean((1, 3))


def check_grids(raw_grid, jpeg_grid, name: str) -> None:
    """Refuse to index one raster's blocks with the other's when the grids differ."""
    if tuple(raw_grid) != tuple(jpeg_grid):
        raise ValueError(
            f"{name}: RAW block grid {tuple(raw_grid)} != JPEG block grid {tuple(jpeg_grid)}; "
            "the two rasters do not cover the same window, refusing to compare"
        )


def sha256(path: Path) -> str:
    import hashlib

    return hashlib.sha256(path.read_bytes()).hexdigest()


def run(folder: Path) -> dict:
    import numpy as np
    import rawpy
    from PIL import Image

    Image.MAX_IMAGE_PIXELS = None

    def raw(name):
        with rawpy.imread(str(folder / f"XT2FAR2{name}.RAF")) as r:
            a = r.raw_image_visible.astype(np.float32)
        # Window: raw_image_visible is 6032x4028 (RAF visible area incl. 16 px
        # border on each side); the 6000x4000 crop at (16,16) is the area the
        # camera writes to the 6000x4000 JPEG, same orientation (no rotation).
        return _blocks(a[16:4016, 16:6016], np)

    def luma(name):
        im = np.asarray(Image.open(folder / f"XT2FAR2{name}.JPG").convert("RGB")).astype(np.float32)
        y = 0.2126 * im[..., 0] + 0.7152 * im[..., 1] + 0.0722 * im[..., 2]
        return _blocks(y, np)

    base_grid = raw("HTP0D")
    lumas = {}
    for n in HIGHLIGHT + SHADOW:
        grid = luma(n)  # decode each JPEG once
        check_grids(raw(n).shape, grid.shape, n)
        check_grids(base_grid.shape, grid.shape, n + " vs baseline")  # indices come from the baseline grid
        lumas[n] = grid.ravel()
    jl = lumas["HTP0D"].reshape(base_grid.shape)
    corr = float(np.corrcoef(base_grid.ravel(), jl.ravel())[0, 1])
    if corr < 0.9:
        raise ValueError(f"RAW/JPEG block brightness correlation {corr:.3f} < 0.9: window or orientation wrong")
    base = base_grid.ravel()
    order = np.argsort(base)
    idx = [order[int(q * len(order)) - 5: int(q * len(order)) + 5] for q in QUANTILES]
    out = {"raw_jpeg_block_correlation": round(corr, 4), "block_grid": list(base_grid.shape),
           "sha256": {f"XT2FAR2{n}.{e}": sha256(folder / f"XT2FAR2{n}.{e}")
                      for n in HIGHLIGHT + SHADOW for e in ("RAF", "JPG")},
           "quantiles": QUANTILES, "raw_level_at_quantile": [round(float(base[i].mean())) for i in idx]}
    for axis, names in (("highlight", HIGHLIGHT), ("shadow", SHADOW)):
        table = [[float(lumas[n][i].mean()) for i in idx] for n in names]
        out[axis + "_luma"] = [[round(v, 1) for v in row] for row in table]
        out[axis + "_slope_per_step"] = [
            round(slope(LEVELS, [row[j] for row in table]), 2) for j in range(len(QUANTILES))
        ]
    return out


def main(argv: list[str]) -> int:
    if len(argv) < 2:
        print(__doc__)
        return 2
    res = run(Path(argv[1]))
    text = json.dumps(res, indent=1)
    if len(argv) > 2:
        Path(argv[2]).write_text(text)
    print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
