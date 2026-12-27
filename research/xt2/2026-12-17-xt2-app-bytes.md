# X-T2 LOAD-100 · Stock handoff to the decoded image

Use [LOAD-99 inputs](2026-12-17-xt2-app-range.md) privately on
a77d5ad81f258cd8d2acbadffa015bbeddcd0131 plus this change.

```bash
set -o pipefail
python -B -m tools.xt2_fw.shared_wait "$ROM" "$PRIOR" "$PROBE" "$DAT" "$SFDP" "$BODY" "$PL330" "$LZ" --transfer --consumer --app-stack --app-zero --app-data reference --distributor --interface --arguments --consumption --spi --app-timer --app-stop --reload --app-range --app-bytes | sha256sum
```

## What executed

All four serialized primary runs reach the first fetch of 0xcf7c60.
The last data read is a word from 0x7f4f8 at 0x58bf0. The last four
starts span 0x58bf0 through 0x58bfc. Require the target to match
the word at decoded base plus 12, the loader's 0xf7d4 and the saved
[first-image R0](2026-12-17-xt2-stock-transfer.md) at 0x7f4f8.
Check all 4,584,284 decoded bytes against the pinned digest.
The emulator refuses the fetch on its non-executable mapping.

| Register at fetch | Value |
| --- | --- |
| PC | 0xcf7c60 |
| R0 | 1 |
| R1 | 0x2001e |
| SP | 0x857e0 |
| LR | 0x58c00 |

The register digest covers R0–R12, SP, LR and CPSR. These are
observations at a stock call boundary. No decoded instruction has
executed yet. No custom component ABI, return behavior or supported
extension mechanism has been established. Next execute the verified
stock target with the live state and check its first dependencies.

## Initialization before the call

From the refused byte store, check 174,095 starts and 99,040 data
accesses including 23 stack reads with guest provenance. Three
regions begin at 0x10c000, 0x12c004 and 0x14c008. Each receives
a 20-byte copy from 0x5ba04, 32 further bytes of fields, and
131,008 zero bytes. A later halfword write revisits offset 26 in
each region. Require complete guest write coverage of 131,060 bytes
per region, reject accesses to the 16-byte gaps, and compare final
memory with the recorded writes. No guest readback of these regions
occurred before the call. The host comparison checks final state.

Unicorn 2.1.4 sorted JSON with newline SHA-256
`ab9de6d1805fb208f10bd1ef4579123cc7b2c8661879cd31653736dcc5a43049`.
LOAD-9 environment, `python -B -m pytest -q tests/test_xt2_*.py` passed
1,067 tests and 259 subtests with one dependency warning.
