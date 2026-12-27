"""Deterministic survey/diff for an X-T2 FujiMod configuration-store dump.

This is the reproducible tooling behind
``research/xt2/2026-12-15-config-dump-survey.md``. It never embeds or commits
the dump: every function takes a path or raw bytes, so the sensitive binary
stays in local custody while the *method* and the *claims* are reproducible.

Run against a locally-held dump:

    python -B -m tools.xt2_config_survey survey /path/to/configuration.bin
    python -B -m tools.xt2_config_survey diff   /path/to/before.bin /path/to/after.bin

``diff`` is the DEP-CONFIG-DIFF workflow: dump, change exactly one known
setting on the body, dump again, and the reported changed byte-ranges are that
setting's storage. That is the reliable way to locate the recipe/bank-selection
and white-balance fields, which a single image cannot reveal.

Evidence class: SO (operates on observed bytes) / INT (the record/region
interpretations). No camera I/O; read-only over files already on disk.
"""

from __future__ import annotations

import hashlib
import re
import struct
import sys
from typing import Dict, List, Sequence, Tuple

PAGE = 256


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def nonzero_page_runs(data: bytes, page: int = PAGE) -> List[Tuple[int, int]]:
    """Contiguous runs of non-zero pages, as (start_offset, end_offset) bytes."""
    n = len(data) // page
    runs: List[Tuple[int, int]] = []
    start = None
    for i in range(n):
        hot = any(data[i * page:(i + 1) * page])
        if hot and start is None:
            start = i
        elif not hot and start is not None:
            runs.append((start * page, i * page))
            start = None
    if start is not None:
        runs.append((start * page, n * page))
    return runs


def stride_records(
    data: bytes,
    start_offset: int,
    body_pages: int,
    stride_pages: int,
    page: int = PAGE,
) -> List[int]:
    """Offsets of fixed-size records: ``body_pages`` non-zero then zero padding
    up to ``stride_pages``, repeated while the pattern holds from start_offset.
    """
    n = len(data) // page
    i = start_offset // page
    out: List[int] = []
    while i + stride_pages <= n:
        body = data[i * page:(i + body_pages) * page]
        tail = data[(i + body_pages) * page:(i + stride_pages) * page]
        if any(body) and not any(tail):
            out.append(i * page)
            i += stride_pages
        else:
            break
    return out


def ascii_strings(data: bytes, minlen: int = 4) -> List[str]:
    return [m.decode("latin1") for m in re.findall(rb"[\x20-\x7e]{%d,}" % minlen, data)]


def keyword_hits(data: bytes, keywords: Sequence[str], minlen: int = 4) -> Dict[str, List[str]]:
    strings = set(ascii_strings(data, minlen))
    out: Dict[str, List[str]] = {}
    for k in keywords:
        hits = sorted(s for s in strings if k.lower() in s.lower())
        if hits:
            out[k] = hits
    return out


def le16_occurrences(data: bytes, values: Sequence[int]) -> Dict[int, int]:
    return {v: data.count(struct.pack("<H", v)) for v in values}


def byte_diversity(
    data: bytes, start: int, end: int, block: int = 0x1000
) -> List[Tuple[int, int, int, int]]:
    """Per-block (offset, distinct_bytes, zero_pct, ff_pct)."""
    out = []
    for b in range(start, min(end, len(data)), block):
        blk = data[b:b + block]
        if not blk:
            continue
        out.append(
            (
                b,
                len(set(blk)),
                100 * blk.count(0) // len(blk),
                100 * blk.count(0xFF) // len(blk),
            )
        )
    return out


def diff(data_a: bytes, data_b: bytes, page: int = PAGE) -> List[Tuple[int, int]]:
    """Changed byte ranges between two dumps, coalesced per page.

    Returns (offset, length) runs where the two images differ. This is the
    DEP-CONFIG-DIFF primitive: with a controlled one-setting change between the
    two dumps, the returned ranges localise that setting's storage.
    """
    n = min(len(data_a), len(data_b))
    changed_pages = [
        i
        for i in range((n + page - 1) // page)
        if data_a[i * page:(i + 1) * page] != data_b[i * page:(i + 1) * page]
    ]
    runs: List[Tuple[int, int]] = []
    for i in changed_pages:
        off = i * page
        if runs and runs[-1][0] + runs[-1][1] == off:
            runs[-1] = (runs[-1][0], runs[-1][1] + page)
        else:
            runs.append((off, page))
    if len(data_a) != len(data_b):
        runs.append((n, abs(len(data_a) - len(data_b))))
    return runs


def survey(path: str) -> Dict[str, object]:
    data = open(path, "rb").read()
    runs = nonzero_page_runs(data)
    strings = ascii_strings(data)
    return {
        "path": path,
        "sha256": sha256(data),
        "size": len(data),
        "page": PAGE,
        "nonzero_pages": sum((b - a) // PAGE for a, b in runs),
        "nonzero_runs": runs,
        "ascii_string_count": len(strings),
        "calibration_records_0x2df00": stride_records(data, 0x02DF00, 9, 12),
        "head_diversity_0x0_0x18000": byte_diversity(data, 0x0, 0x18000),
    }


def _main(argv: List[str]) -> int:
    if len(argv) >= 3 and argv[1] == "survey":
        rep = survey(argv[2])
        print(f"sha256   {rep['sha256']}")
        print(f"size     {rep['size']} bytes, {PAGE}-byte pages")
        print(f"nonzero  {rep['nonzero_pages']} pages in {len(rep['nonzero_runs'])} runs")
        print(f"strings  {rep['ascii_string_count']} ascii runs >=4")
        print(f"calib    {len(rep['calibration_records_0x2df00'])} stride-12 records at 0x2df00")
        return 0
    if len(argv) >= 4 and argv[1] == "diff":
        a = open(argv[2], "rb").read()
        b = open(argv[3], "rb").read()
        runs = diff(a, b)
        print(f"{len(runs)} changed range(s):")
        for off, length in runs:
            print(f"  0x{off:06x} +{length}")
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    raise SystemExit(_main(sys.argv))
