# X-T2 LOAD-87 · Stock entry to first refused stack store

Use the [LOAD-86 inputs](2026-12-17-xt2-stock-transfer.md) privately
at fea8278eb1100802ceb3e6637cecf70e05342850 plus this change.

```bash
set -o pipefail
python -B -m tools.xt2_fw.shared_wait "$ROM" "$PRIOR" "$PROBE" "$DAT" "$SFDP" "$BODY" "$PL330" "$LZ" --transfer --consumer | sha256sum
```

Repeat the original first-fetch refusal. Verify the live register
digest again, the first DMA input digest and the first 113408
resident bytes against the pinned 4.41 input. Only the complete
pages in [0x40000, 0x5b000) become read/execute in this separate
Unicorn comparison. Retain the final partial page for data.
Resume at the existing guest PC without writing registers or code.

All four cases start at 0x57980 and follow the same 67 instruction
starts including the faulting store. Verify 16 word reads against
the image, including five from the last partial page. The first
store from 0x49004 attempts a nonzero word at 0x857dc with SP
0x85800. Stop on the unmapped write. Neither original argument
buffer is directly read in this interval. Next check the stack
range against stock writes before accepting any subsequent reads.

This is execution of stock application instructions under two-word
serialized visibility. It does not demonstrate a custom entry, ID,
whole-system boot, physical behavior or installable packaging.

Unicorn 2.1.4 sorted JSON with newline SHA-256
`fb35b77cdfec88dfb603a20eb0884147b8c1851b3fef5af696c62b408f9d5298`.
LOAD-86 unchanged. LOAD-9 environment,
`python -B -m pytest -q tests/test_xt2_*.py` passed 999 tests and
259 subtests with one dependency warning.
