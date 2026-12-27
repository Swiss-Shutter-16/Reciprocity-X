# X-T2 LOAD-130 · One stock call spans both cores

Use 1667ff0ae12ed6d7f9d8bb4051a40dc8fc23936c plus this change.
Run both [LOAD-129 commands](2026-12-17-xt2-peer-lock.md) with
`--peer-continuation` before the pipe. Retain the serialized timing,
event and controller assumptions. Hold the primary at 0x402dc.

The last unmatched primary exit in the [crossing
inventory](2026-12-17-xt2-stock-crossings.md) occurs exactly once
at 0xcf1ef4 followed by 0x566d8. Capture the caller before that
instruction. Require the primary's six final word stores from
0x566d8 at 0x10d9e90 through 0x10d9ea4 to match the current data.
Publish those 24 bytes to previously uninitialized peer stack slots.

The peer at 0x56788 reads all six in order. Require an unmapped fetch
at 0xcf1ef8 with the original R4 through R11 and SP (0x10d9ea8).
The last saved word supplies the return address. No PC assignment,
replacement callee or invented return value is needed. Verify the full
decoded RAM digest from [LOAD-114](2026-12-17-xt2-stock-data.md)
before publishing a single read/execute page at 0xcf1000. The peer
resumes from its own PC, starts 0xcf1ef8 with no data access and stops
at 0xcf1efc.

This closes a stock continuation under the model. It does not establish
a general ABI, custom entry, installable package or physical acceptance.
Next follow the resumed task to its next service or unsupported input.
No private image bytes are included.

Unicorn 2.1.4, four schedules per event state, sorted JSON with newline,
SHA-256

* clear `137af5bc18112d590b0bd22f9d61de383de822e51cdb6f15a99d36a2c9b96acb`
* pending `bb9e52b8a330dc28866e00ac3e5d4c9b5de9874543eccb7744d0de6b010edf4f`

The first combined run raised AttributeError because the harness reused a
module alias. Separate aliases fixed both runs. LOAD-9 environment,
`python -B -m pytest -q tests/test_xt2_*.py` passed 1,267 tests and 259
subtests with one dependency warning.
