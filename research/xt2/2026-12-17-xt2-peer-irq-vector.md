# X-T2 LOAD-120 · Modeled peer wait and stock vector

Use afef2e7259db5b5b29a10f4e2ca6042a5a4bb4af plus this change.
Append `--peer-vector` before the pipe in the [LOAD-119
replay](2026-12-17-xt2-primary-resume.md).

Before resuming the primary after timer return, execute the verified
peer WFI at 0xcf7c58. Require the peer register snapshot unchanged
apart from the next PC at 0xcf7c5c. Hold it there until the primary
request. The CPU models run serially. The wait duration and wake
are modeled, with no claim about physical timing.

Require LOAD-119 eligibility and the same pre-entry checks as the
[primary vector](2026-12-17-xt2-irq-entry.md). The primary remains
at its protected store. Model IRQ entry on the peer only. Check the
existing banked SP at 0x82000 and the saved status and interrupted
PC at 0x81fe0 and 0x81fec. The 42 guest starts plus the next PC
match the primary vector path digest. The three stack reads require
prior guest writes. Compare the four non-stack read locations against
the live primary before use. The peer writes its own copy of 0x5bf3c.
Visibility of that change to the primary is not assumed.

Stop before 0x49328. Next reconstruct the peer acknowledgement from
the controller and track the subsequent guest operations. No handler
return, integrated custom entry or physical acceptance is established.

Unicorn 2.1.4, four schedules, sorted JSON with newline, SHA-256
`119e372141320f2f937d35e38e81e7f6637ac65e947a21c1d76c2b636b2cff6f`.
LOAD-9 environment, `python -B -m pytest -q tests/test_xt2_*.py`
passed 1,167 tests and 259 subtests with one dependency warning.
