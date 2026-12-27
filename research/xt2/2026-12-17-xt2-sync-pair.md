# X-T2 LOAD-71 · Reciprocal shared-word accesses

Run `python -B -m tools.xt2_fw.sync_pair /private/FWUP0010.DAT` with
the pinned 4.41 input in the LOAD-9 environment. The command checks the
whole input and the 64 KiB stock copy before comparing two fixed A32
windows. No guest execution or output files are needed.

| Window | Store PC and offset | Load PC and offset |
| --- | --- | --- |
| Primary 0x714 | 0x720 +0 | 0x744 +4 |
| Second 0xa44 | 0xa50 +4 | 0xa74 +0 |

Observed 12 equal words of 14. Both unequal words preserve direction,
registers and addressing mode. Only the immediate offsets differ. The
windows include the same base construction and zero source, through the
first comparison, excluding different exits. Together with the observed
primary wait, this identifies a candidate
zero store to 0xe988 followed by a read of 0xe984 if execution flows
through the second sequence from its start. Other writers are possible.

There is no demonstrated edge from peer startup
to this sequence. Continue from the [peer clear](2026-12-17-xt2-peer-result.md)
under evidenced device semantics. Require an observed store before
attributing release to the peer. Keep the primary word unchanged during
standalone analysis. No entry substitution, synchronization injection,
hardware timing or boot claim.

LOAD-9 environment, `python -B -m pytest -q tests/test_xt2_*.py`
passed 968 tests and 259 subtests with one dependency warning.
