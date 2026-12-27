# X-T2 LOAD-102 · Decoded stock return and primary wait

Use [LOAD-101 inputs](2026-12-17-xt2-app-decoded.md) privately on
15df493aea235e073f4de83dd2114329cc478ded plus this change.

```bash
set -o pipefail
python -B -m tools.xt2_fw.shared_wait "$ROM" "$PRIOR" "$PROBE" "$DAT" "$SFDP" "$BODY" "$PL330" "$LZ" --transfer --consumer --app-stack --app-zero --app-data reference --distributor --interface --arguments --consumption --spi --app-timer --app-stop --reload --app-range --app-bytes --decoded --resume-call | sha256sum
```

## Call and return

Start at 0xcf00bc. The access at 0xcf00c0 writes a word at
0x12040ac. A second call to 0x49c7c returns to 0xcf0108 with
SP restored to 0x85790. The final start at 0xcf7cec returns to
0x58c00. Compare R4–R11 and SP directly against the live values
saved before the decoded entry at 0xcf7c60. They match, including
SP 0x857e0. R0 is zero on return. The caller overwrites R0 at
0x41f60 before using it. No success convention follows from zero.

All four serialized schedules agree on 8,222 starts, 2,764 memory
operations and 206 checked stack reads after the first callback.
Allow two additional verified decoded pages as code, 0xcee000 and
0xcf2000. Require the first-image fill pages at 0x63000, 0x64000
and 0x70000 to remain cleared before granting data writes.

## Visibility assumption

The controller fill and completion
readback precede this replay. Require the
retained READY registers. The CPU and controller use separate memory.
Model visibility of just two initially zero words, 0x116f3ac and
0x116f3a8. The first access without that visibility fails at 0xcee914.
Check all ten reads in the guarded region against either these words
or actual guest stores, retaining the ten stores from LOAD-101.
Reject partial provenance. This does not establish real cache timing.

## Remaining synchronization

Observe 4,096 more primary starts with the peer still held at 0x164.
After four stack reads, 1,023 nonzero request stores at 0x5bfe4
alternate with reads of the unchanged nonzero word at 0x5bf3c.
Stop at 0x41f74. No acknowledgment is supplied. The bounded window
cannot establish a deadlock. The earlier map model
suggests a peer writer. Next test reachability from the actual peer
state without importing map registers or assigning a response.
The tested caller and callee are stock. No custom entry is proven.

Unicorn 2.1.4 sorted JSON with newline SHA-256
`4ee59aad0f63730c637f2216e7943245e1e9bf5950b89a566ff1438a60154cc0`.
LOAD-9 environment, `python -B -m pytest -q tests/test_xt2_*.py` passed
1,073 tests and 259 subtests with one dependency warning.
