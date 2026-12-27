# X-T2 LOAD-94 · Post-copy initialization

Use [LOAD-93 inputs](2026-12-17-xt2-app-arguments.md) privately on
a7fc35f65e38544cc7da2274c730b4613f82b85c plus this change.

```bash
set -o pipefail
python -B -m tools.xt2_fw.shared_wait "$ROM" "$PRIOR" "$PROBE" "$DAT" "$SFDP" "$BODY" "$PL330" "$LZ" --transfer --consumer --app-stack --app-zero --app-data reference --distributor --interface --arguments --consumption | sha256sum
```

The primary reaches 0x4609c after 3,615 starts from 0x594e0. Its
store to 0x5c56c is in the loader's verified zero fill. Require zero
bytes across [0x5bb00, 0x5d000) before this segment and give only
the additional 0x5c000 page read/write data permissions.

Across four serialized schedules, 8,052 starts precede the refused
store. The pinned 2,719 data accesses include 49 stack reads matched
against earlier guest stores since application stack creation. Of
2,504 byte stores at 0x593c8, 1,480 write zero. No access touches
the copied arguments during this interval. No CBAR site executes.

The next instruction at 0x5ab54 attempts a four-byte store of
0x80000000 to 0xffff1184. Require the emulator protection fault.
Next compare GICD_ICENABLER1 bit 31 against the retained GICv2
model. No interrupt was supplied. The trace does not establish a
component entry contract or execution of a custom identifier.

Unicorn 2.1.4 sorted JSON with newline SHA-256
`aa850fe5212eb664af3a950cc06ba700cdaf56b186751ba57a64ba50bd5e7222`.
LOAD-9 environment, `python -B -m pytest -q tests/test_xt2_*.py` passed
1,042 tests and 259 subtests with one dependency warning.
