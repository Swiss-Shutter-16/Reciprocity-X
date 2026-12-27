# X-T2 LOAD-86 · Primary branch and first fetch

Use the [LOAD-85 inputs and schedule](2026-12-17-xt2-shared-wait.md)
privately. Repeat the command with one additional flag.

```bash
set -o pipefail
python -B -m tools.xt2_fw.shared_wait "$ROM" "$PRIOR" "$PROBE" "$DAT" "$SFDP" "$BODY" "$PL330" "$LZ" --transfer | sha256sum
```

In all four paired cases the primary executes seven consecutive
A32 starts from 0x164 through 0x17c. Five data reads occur, all
words. They visit 0x390, 0xf7d0, 0x394, 0xf7d4 and 0x398 in order.
The first fetch at 0x57980 faults on the emulator's non-executable
mapping. No instruction in that image has retired. Verify the
entire destination page against the inverted stock DAT range
starting at 604 + 0x77000 using the first DMA geometry.

| Register | Observed at fetch refusal | Earlier map replay input |
| --- | --- | --- |
| PC | 0x57980 | 0x57980 |
| R0 | 0xcf7c60 | 0xcf80e0 |
| R1 | 0x1bad8 | 0x900000 |
| CPSR | 0x800000d3 | 0xd3 |
| SP | 0x1d4a0 | — |
| LR | 0x98ec | — |

The PC and R0 equal the two stored image words.
R1 points to the [sender GPIO buffer](2026-12-17-xt2-peer-input.md).
Check all 16 words against the zero-input fixture. This establishes
the pointer and modeled contents only. The size and interpretation
of the full structure need separate evidence from the consumer.
The [earlier replay](2026-12-15-xt2-startup-image-set-and-replay.md)
remains a separate control. Carry the observed state forward without
installing its map arguments. No custom code, package or physical test.

Unicorn 2.1.4 sorted JSON with newline SHA-256
`744e87108c356716c292197f03c328f726f536fa4b0c9b4883e288acba049e41`.
LOAD-85 unchanged. In the LOAD-9 environment
`python -B -m pytest -q tests/test_xt2_*.py` passed 995 tests and
259 subtests with one dependency warning.
