# X-T2 LOAD-76 · Stock page C and the ADC boundary

Use [LOAD-75 inputs and assumptions](2026-12-17-xt2-peer-transfers.md)
on c9df422bfa2828016297aad456cde764dd9770b6 plus this change.

```bash
set -o pipefail
python -B -m tools.xt2_fw.peer_wake "$ROM" "$PRIOR" "$PROBE" --compare-dat "$DAT" --peer-stack --shared-timer "$SFDP" --peer-record --peer-serial --peer-bank --peer-send --peer-readback --peer-data --peer-transfers --peer-page | sha256sum
```

Pin bytes 0xc000 through 0xcfff from the verified 64 KiB copy,
map read and execute only in the additional replay, then compare
the mapping with the source. Page SHA-256
`346d80f54b335010314bdd29756a94211f2f10969741ceaa6c4cacf744b4067d`.

All four sender schedules under both disconnected assumptions match
the first 10476 low starts of LOAD-75. The next instruction is at
0xcad4 without assigning a new PC. Seven starts on page C and three
other starts lead to a refused zero word store from 0x8970 at
0xfff19008. The stock instruction sequence and 3373 stack access
locations and widths match across the eight cases.

FujiMod b9528f1c0f36c6e87f0b16d3ebe83f1ccff3d61e
catalog/bodies/xt2/body.json selects XPP. Its catalog/soc/xpp/blocks/adc.json
places the ADC at 0xfff19000. Under crates/emulator-xpp/src/adc.rs
the attempted store would clear power-down. This contract comes from
X-T20 2.11. No ADC write completed or physical sample was observed.
Next test register setup separately from conversion timing and inputs.
The primary remains parked during this serialized peer replay.

Unicorn 2.1.4 sorted JSON with newline SHA-256
`020191d7f7f6b3552b3c0d8d242ff5b95a813f158b805ba03e6ad6263fb2ece7`.
LOAD-75 reproduced unchanged. LOAD-9 environment,
`python -B -m pytest -q tests/test_xt2_*.py` passed 904 tests and
259 subtests with one dependency warning.
