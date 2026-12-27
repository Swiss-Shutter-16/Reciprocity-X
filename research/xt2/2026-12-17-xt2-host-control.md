# X-T2 LOAD-140 · Bus power and processor delay

Use the unchanged private [clock inputs](2026-12-17-xt2-host-clock.md)
on f7462442bdbaceab0d7c1e9a0d4bbf48dbe44dc0 plus this change.
Reproduce with Unicorn 2.1.4 and the LOAD-9 environment.

```sh
set -o pipefail
python -B -m tools.xt2_fw.host_control "$ROM" | sha256sum
```

Expected SHA-256 of sorted JSON including newline
`4b88f027074c05124a426e6e6640e496c5d3bd74b3284e01a98f5c87b0009c20`.

All 16 finite clock cases preserve the earlier instruction path through
the first power write. The [reference wrapper](https://github.com/justjake/fujimod/blob/b9528f1c0f36c6e87f0b16d3ebe83f1ccff3d61e/crates/emulator-xpp/src/sd.rs)
splits the low two bytes at offset 0x228. Host control stays zero,
power control changes from 14 to 15. These are captured writes only.
No electrical effects, medium or card replies are modeled.

## Why virtualize the counter

In one diagnostic run of native Unicorn, 387 of 785 successive
cycle comparisons went backwards. That count is incidental and
excluded from the reproducible evidence. A longer budget alone
did not establish a reliable time source.

The [pinned Armv7-A model](https://github.com/justjake/fujimod/blob/b9528f1c0f36c6e87f0b16d3ebe83f1ccff3d61e/crates/emulator-cpu/src/armv7a.rs)
identifies the PMU register group for emulation, file SHA-256
`268e992defb3d0e50335331c166431b095ccdcd30625a732a1844133cfd340e8`.
Here the hook decodes unconditional A32 coprocessor operations,
implements only the observed control/reset and bit-31 enable/disable
subset and samples elapsed virtual cycles modulo 2^32. Each handled
operation advances sequentially by four bytes. The original ROM performs
all comparisons and branches. No instruction patch or branch target is
supplied. First stop before sampling. Re-run from reset and require
the same path through that checkpoint under each virtual rate.

| Virtual cycles per instruction start | Samples | Result in all 16 cases |
| ---: | ---: | --- |
| 0 | Budget limited | Still waiting at start 4096 |
| 100000 | 251 | Counter disabled, timeout write refused |
| 200000 | 126 | Same write, 625 fewer starts |

The frozen case counts samples before the final budgeted start.
Both accelerated cases cross 125 million cycles, then attempt a
word write of 0x000ee107 at 0xfff9222c. No timeout setting takes effect.
These rates bound simulation cost and have no calibration to the X-T2.
This is still a single-core discovery experiment using modeled reset
inputs. Next verify timeout and interrupt controls up to the first
guest command. No media delivery, component entry or packaging proven.
