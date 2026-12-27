# X-T2 LOAD-88 · Application stack and zero store

Use the [LOAD-87 inputs](2026-12-17-xt2-stock-consumer.md) privately
at 669fe024c8541a79223177c6455477711cdc7c13 plus this change.

```bash
set -o pipefail
python -B -m tools.xt2_fw.shared_wait "$ROM" "$PRIOR" "$PROBE" "$DAT" "$SFDP" "$BODY" "$PL330" "$LZ" --transfer --consumer --app-stack | sha256sum
```

After the stock store refusal, back one non-executable page and
retry the same guest instruction. Track every stack word independently
in [0x857c8, 0x85800). Require a matching prior guest store for each
aligned word read. Check the nine initial word stores from 0x49004,
two passes over the pair of literal reads, then nine matching reads
from 0x4908c. A preliminary expectation of one pass failed and is
retained as a synthetic negative control.

Across all four cases the next 194642 instruction starts remain in
the first verified image. The memory trace has 40 operations including
the final attempted word store. Stock at 0x5889c attempts to write zero
at 0x108000 with SP 0x857d8. The unmapped write is refused. Next
establish its extent without introducing readable uninitialized data.
This experiment inherits the serialized assumptions. No custom
component, package or hardware acceptance is established.

Unicorn 2.1.4 sorted JSON with newline SHA-256
`6a61b9adcb30e1ef64031564cc56af65152488f8eff8e79fb6f3c79c49d3b6c2`.
LOAD-87 unchanged. LOAD-9 environment,
`python -B -m pytest -q tests/test_xt2_*.py` passed 1008 tests and
259 subtests with one dependency warning.
