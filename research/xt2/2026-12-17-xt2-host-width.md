# X-T2 LOAD-149 · Bus width and first block request

Use [LOAD-148](2026-12-17-xt2-host-selection.md) with Unicorn 2.1.4.
Start from each of the 256 paths through block length setup. Require
matching instruction paths through the addressed CMD55. The [pinned
host](https://github.com/justjake/fujimod/blob/b9528f1c0f36c6e87f0b16d3ebe83f1ccff3d61e/crates/emulator-ip/src/sdhci/host.rs)
models argument 2 to ACMD6 as a four-bit width request. Model two-start
completion or timeout. A successful reply is a synthetic 0x920.
No data lanes or physical clock rates are simulated.

```sh
set -o pipefail
python -B -m tools.xt2_fw.host_width "$ROM" | sha256sum
python -B -m pytest -q tests/test_xt2_*.py
```

Sorted JSON with newline, SHA-256
`eab34bfdfecff12fa30cb376f04c5f13f7407df7ab14dbf62aeefcc3b389c288`.

| Case | Runs | Stop | Starts after CMD55 |
| --- | ---: | --- | ---: |
| CMD55 timeout | 256 | Wrapper reset | 67 |
| ACMD6 timeout | 256 | Wrapper reset | 95 |
| Successful commands, no clock readback | 256 | Clock read | 50 |
| Successful commands and clock readback | 256 | CMD17 attempt | 130 standard, 131 high capacity |

The extended run matches the clock-read prefix. Return the previous
timeout field alongside the modeled clock. The ROM gates the card
clock, changes the divider and re-enables it before writing 0x0f02
to host and power control. Capture setup writes only. Both capacity
cases set the system address register, argument zero and a block
count of one with length 512. The transfer mode requests a read with
DMA disabled. A system address write alone proves no transfer.

Stop before processing CMD17. Address zero cannot distinguish byte
from block addressing. No sector data, card layout, file lookup,
boot acceptance or component entry was observed. Next compare an
unanswered request and a modeled read timeout before supplying any
data. The SD selection remains a discovery input.
