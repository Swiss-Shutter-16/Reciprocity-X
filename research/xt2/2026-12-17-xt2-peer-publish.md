# X-T2 LOAD-115 · Serialized peer publication at dispatch

Use a30e70705b4df795baba6c6ae6bbbf653a6ddc78 plus this change.
Append `--peer-publish` before the pipe in the [LOAD-114 private
replay](2026-12-17-xt2-stock-data.md). Four schedules, Unicorn 2.1.4,
sorted JSON with newline, SHA-256
`7187f418a94be8652a50c9ea000b309f0a40f3e7227e11b244bad8ad40f81582`.
LOAD-9 environment, `python -B -m pytest -q tests/test_xt2_*.py`
passed 1,140 tests and 259 subtests with one dependency warning.

## Producers

Capture peer writes during [LOAD-109](2026-12-17-xt2-peer-selection.md).
For these two words require exactly one aligned write each in this order.
Require all eight bytes still pending, agreement with peer memory and
the peer data history, and a difference from the old primary words.
Validate both before copying either into the primary emulator.

| Peer PC | Address | Primary read PC |
| --- | --- | --- |
| 0x40104 | 0x70938 | 0x487cc |
| 0x40114 | 0x5bf94 | 0x487d8 |

The second word publishes 0x708a0. The first is at offset 0x98 of
that record. This replay assumes serialized visibility at the retry.
The peer is held before WFI. All other pending bytes remain guarded.
The observed write history does not prove physical cache coherence.

## Timer boundary

Stop with channel 15 at zero before the [modeled periodic
reload](2026-12-17-xt2-app-reload.md). Both flash timing variants
agree within each clock delay. There are 88 accesses and no new timer
samples. No interrupt has been injected.

| Lock delay | Ticks at retry | Starts to tick 480000 | Next PC |
| ---: | ---: | ---: | --- |
| 2 | 387134 | 92866 | 0x590dc |
| 32 | 387164 | 92836 | 0x590e4 |

Next check the first expiry at tick 480001, including what routing is
supported and whether the primary can accept an interrupt. Stock model
only. No integrated custom entry or package.
