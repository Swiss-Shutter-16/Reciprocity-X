# X-T2 LOAD-99 · Range initialization and byte transfer boundary

Use [LOAD-98 inputs](2026-12-17-xt2-app-reload.md) privately on
bfac8beb340d6c585e1a89c1187dd746ea35ceb8 plus this change.

```bash
set -o pipefail
python -B -m tools.xt2_fw.shared_wait "$ROM" "$PRIOR" "$PROBE" "$DAT" "$SFDP" "$BODY" "$PL330" "$LZ" --transfer --consumer --app-stack --app-zero --app-data reference --distributor --interface --arguments --consumption --spi --app-timer --app-stop --reload --app-range | sha256sum
```

The 4 KiB candidate range straddles two emulator pages. Permit
only these four guest word stores in order across both pages.
Reject all reads and verify the stored values at the end.

| PC | Address |
| --- | --- |
| 0x40f70 | 0x16d010 |
| 0x40f74 | 0x16d00c |
| 0x40f78 | 0x16c014 |
| 0x40f84 | 0x16c018 |

The first value must match the refused store. No claim is made
about other bytes in the range. Require the previously cleared
pages at 0x5d000 and 0x7e000 to remain zero before granting
read/write data permissions.

Compare the mixed page with the stock image through 0x5bac7 on
entry. During this interval 0x55980 and 0x5598c write words at
0x5ba90 and 0x5ba94. Record their actual values in a comparison
buffer and require the entire prefix to match it afterwards.
Keep this page data-only throughout the interval.

All four schedules produce 6,077 starts and 1,984 accesses, with
78 checked stack reads. At 0x567cc the guest reads a byte at
0x5ba04. At 0x567d0 it attempts to store that byte at 0x10c000,
immediately beyond the [earlier table](2026-12-17-xt2-app-zero.md).
The unmapped store is refused. Next verify the extent and use of
the transfer. No custom component executes in this segment.

Unicorn 2.1.4 sorted JSON with newline SHA-256
`41c08dc6c1cf0bf4763e8002aeb1ce760d1171c37cf90bda56aac1bdcdeed91f`.
LOAD-9 environment, `python -B -m pytest -q tests/test_xt2_*.py` passed
1,064 tests and 259 subtests with one dependency warning.
