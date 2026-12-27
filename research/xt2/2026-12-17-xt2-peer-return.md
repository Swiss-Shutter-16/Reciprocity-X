# X-T2 LOAD-126 · Interrupted peer context save

Use 7cd05ea6ab0dd8f9dba144c6f646f93994b32efc plus this change.
Append `--peer-return` before the pipe in the [LOAD-125
replay](2026-12-17-xt2-peer-region.md).

Start recording primary writes after the peer's initial selection.
The latest primary writers at 0x48e20 and 0x48a6c produce the
words at 0x5bfa0 and 0x5bfb8. In this serialized visibility model
publish those two checked words before testing the exit path.
Preserve the peer's own 0x40340 write to 0x5bf3c. Require agreement
with both the primary and the retained shadow for the reads of
0x5bf94 and 0x70940. Retain the peer MPIDR model at 0x40394 and
0x40458. The primary is still held at its request.

All four schedules take 64 starts and 44 data accesses to 0x4049c.
The task record at 0x708a0 now holds SP 0x10da708 at offset 8.
Check 16 words from 0x10da70c against the snapshot after WFI in
LOAD-120. They match CPSR, R0 through R12, LR and resume PC 0xcf7c5c
in that order. The frame ends at the old SP 0x10da74c. The first
word at the new SP is not interpreted.

This is a context save. The peer has not returned to the interrupted
PC. Next check the word at 0x5c074 before following scheduler selection.
No new task entry, custom execution or camera behavior established.

Unicorn 2.1.4, four schedules, sorted JSON with newline, SHA-256
`c08620f1f802e655c7f0708207d704d7db8e12a0258c9186bad22d6422a8b226`.
LOAD-9 environment, `python -B -m pytest -q tests/test_xt2_*.py`
passed 1,216 tests and 259 subtests with one dependency warning.
