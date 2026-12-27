"""Block-luma comparison of DR200/DR400 JPEGs against a DR100 baseline JPEG (X-T2, local files).

    python -B -m tools.xt2_dr_jpeg_compare <dir> [out.json]

<dir> holds XT2FAR2HTP0D.JPG (baseline), XT2FAR2DR200.JPG, XT2FAR2DR400.JPG (never committed).
Recipe: luma = 0.2126 R + 0.7152 G + 0.0722 B on 8-bit sRGB values; mean over 40x40 px blocks
(partial edge blocks dropped); blocks sorted by baseline luma; at each quantile q the mean over the
10 blocks ending at index int(q*N) is reported for the baseline, and for the other file at the SAME
blocks. Needs numpy and Pillow.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

QUANTILES = (0.02, 0.1, 0.25, 0.5, 0.75, 0.9, 0.98)
BLOCK = 40
HALF = 5


def block_luma(rgb, np):
    y = 0.2126 * rgb[..., 0] + 0.7152 * rgb[..., 1] + 0.0722 * rgb[..., 2]
    h, w = y.shape[0] // BLOCK, y.shape[1] // BLOCK
    return y[: h * BLOCK, : w * BLOCK].reshape(h, BLOCK, w, BLOCK).mean((1, 3)).ravel()


def sample(base, other, np):
    """Mean of base and other over the blocks around each baseline quantile."""
    order = np.argsort(base)
    idx = [order[int(q * len(order)) - HALF: int(q * len(order)) + HALF] for q in QUANTILES]
    return [float(base[i].mean()) for i in idx], [float(other[i].mean()) for i in idx]


def run(folder: Path) -> dict:
    import numpy as np
    from PIL import Image

    Image.MAX_IMAGE_PIXELS = None

    def load(n):
        return block_luma(np.asarray(Image.open(folder / f"XT2FAR2{n}.JPG").convert("RGB")).astype(np.float32), np)

    base = load("HTP0D")
    out = {"quantiles": QUANTILES}
    for n, key in (("DR200", "dr200_minus_base"), ("DR400", "dr400_minus_base")):
        o = load(n)
        b, v = sample(base, o, np)
        out["baseline_luma"] = [round(x, 1) for x in b]
        out[key] = [round(x - y, 1) for x, y in zip(v, b)]
        out["corr_" + n.lower()] = round(float(np.corrcoef(base, o)[0, 1]), 3)
    return out


def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return 2
    res = json.dumps(run(Path(argv[1])), indent=1)
    if len(argv) > 2:
        Path(argv[2]).write_text(res)
    print(res)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
