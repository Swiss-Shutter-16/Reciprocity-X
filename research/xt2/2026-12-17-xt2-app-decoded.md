# X-T2 LOAD-101 · Live decoded entry and first stock callback

Use [LOAD-100 inputs](2026-12-17-xt2-app-bytes.md) privately on
2c435808a306d901ddbc39df2ba765b630bbf59e plus this change.

```bash
set -o pipefail
python -B -m tools.xt2_fw.shared_wait "$ROM" "$PRIOR" "$PROBE" "$DAT" "$SFDP" "$BODY" "$PL330" "$LZ" --transfer --consumer --app-stack --app-zero --app-data reference --distributor --interface --arguments --consumption --spi --app-timer --app-stop --reload --app-range --app-bytes --decoded | sha256sum
```

## Observed control flow

Recheck the decoded image and live handoff registers. Give read and
execute permissions only to the two additional pages at 0xcf7000
and 0xcf0000. Resume the stock instruction at 0xcf7c60 without
editing any register. The first 49 starts include the call to
0xcf0034 and a byte read at 0x950008. Verify the full 1 KiB DMA
image containing this byte.

The next instruction starts in the first image at 0x49c7c with
SP 0x85790 and LR 0xcf00bc. After 562 starts in the first image,
PC is 0xcf00bc and SP is again 0x85790. Stop before that next
decoded instruction. The application callback has returned.
The original caller at 0x58c00 has yet to regain control.

## Model boundaries

Require the two earlier fill pages at 0x79000 and 0x7a000 to be
zero before enabling data writes. The separate controller
fill covers the seven new data pages.
Its bytes were never installed in the CPU context. Permit only the
ten observed word stores there, six from the decoded entry and four
from the callback. Reject all guest reads there and verify each
written word. This avoids supplying an assumed initial value.

All four serialized schedules match the 611-start path and 212
data operations. Check 28 stack reads against prior guest stores.
This proves a stock call and return under the stated model.
A supported custom component contract and integrated build ID
remain unverified. Next follow the decoded caller's continuation.

Unicorn 2.1.4 sorted JSON with newline SHA-256
`fa87390a7efd2c6a26ec4f0a21814c767b7c46395a57dc0e91ead35f3621d59c`.
LOAD-9 environment, `python -B -m pytest -q tests/test_xt2_*.py` passed
1,069 tests and 259 subtests with one dependency warning.
