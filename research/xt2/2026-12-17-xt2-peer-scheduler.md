# X-T2 LOAD-127 · Stock task selection across cores

Use bd2d1fb20e1e96b0a4311cd67c40f3e66e197bd8 plus this change.
Append `--peer-scheduler` before the pipe in the [LOAD-126
replay](2026-12-17-xt2-peer-return.md). Keep both serialized CPU
contexts, the existing clock model and the reference MPIDR convention.

| Primary writer | Word | Observation |
| --- | --- | --- |
| 0x405c8 | 0x5c074 | Zero matches the peer copy |
| 0x48b34 | 0x70a88 | Task state initially one |
| 0x40124 | 0x709f4 | Record offset 4 |
| 0x440bc | 0x70a08 | Record offset 24 |

Check each final primary guest store before sharing those words.
With the primary paused, the peer leaves the saved idle frame and
reads 0x709f0 from 0x5bfb8. This is the primary's [stock task
record](2026-12-17-xt2-primary-selection.md). Observe three complete
iterations at 0x400c8, each reading state one. This finite schedule
uses 57 starts and 15 accesses and makes no liveness claim.

Retry the refused primary store with the original address, width and
value. The controller already processed this single request in the
earlier replay. Do not deliver a second interrupt. Restore distributor
protection after this one instruction. Over 93 starts and 46 accesses
the primary stores its SP 0x10d9e4c at 0x709f8 and changes 0x70a88 to
0x8001. Stop the primary at 0x402b0. The peer still sees one.

Expose just the two updated words. In 30 starts and 12 accesses the
peer leaves the loop, stores one to the state word, selects 0x709f0
at 0x5bf94 and loads that same SP. Stop at 0x58cec with LR 0x40140
before using the new stack. No task stack bytes were transferred.
Next check stack ownership and guest frame provenance before use.
No resumed task, custom entry, packaging or physical acceptance claimed.

Unicorn 2.1.4, four schedules, sorted JSON with newline, SHA-256
`c8913b502c399214aaaeab0b1a3b566bf70e1e900a089003178a1cdd9f49b18a`.
LOAD-9 environment, `python -B -m pytest -q tests/test_xt2_*.py`
passed 1,227 tests and 259 subtests with one dependency warning.
