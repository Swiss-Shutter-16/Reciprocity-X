# X-T2 LOAD-124 · Stock peer SGI0 dispatch

Use eedbb55c0daa7452e5d7d3fddb6351893e712369 plus this change.
Append `--peer-dispatch` before the pipe in the [LOAD-123
replay](2026-12-17-xt2-peer-system-stack.md).

0x5c5a4 falls within the first fill [0x5bb00, 0x7fec0).
Check the primary zero before application consumption permits
page writes. Watch both CPUs for writes overlapping the slot from
then until dispatch, including writes of zero. Require both copies
zero before the peer read. No value is copied into the slot.
The peer page was initialized blank in the serialized model.
This does not demonstrate physical cache coherence.

At 0x4c3e8 the guest reads the zero word and takes the path from
0x4c3f0 to 0x4c408, returning through 0x4c40c. No indirect handler
is entered here. This unused slot supplies no evidence of a supported
component interface. The guest restores the four System stack words
and switches back to IRQ mode at 0x406a0. Recheck both shared words
against retained producers and the primary. Retain the frozen timer
and peer MPIDR model at 0x48cd8.

Across both clock delays and flash schedules, 64 starts and 26 data
accesses reach 0x56cd8 with SP 0x81fb4 and LR 0x56614. Stop before
the halfword read. Next check core-specific region state and visibility
before resuming service. No SGI completion or custom execution claimed.

Unicorn 2.1.4, four schedules, sorted JSON with newline, SHA-256
`4cfff8f3533b4faef913cc7753aabfb6577e3d6a8fc6d83801242642ae92e75a`.
LOAD-9 environment, `python -B -m pytest -q tests/test_xt2_*.py`
passed 1,198 tests and 259 subtests with one dependency warning.
