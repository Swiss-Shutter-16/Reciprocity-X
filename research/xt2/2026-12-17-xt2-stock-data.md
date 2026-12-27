# X-T2 LOAD-114 · Stock data change and first differing peer word

Use dfa03a43d3b2c5eeca45d8b6c33342d88701cf01 plus this change.
Append `--stock-data` before the pipe in the [LOAD-113 private
replay](2026-12-17-xt2-primary-visibility.md). Four schedules,
Unicorn 2.1.4, sorted JSON with newline, SHA-256
`61d5aed7b8947e40ef1c37f30d258b403e69ce3bd68fae8e8e17a3811a16b1ea`.
LOAD-9 environment, `python -B -m pytest -q tests/test_xt2_*.py`
passed 1,133 tests and 259 subtests with one dependency warning.

## Stock data observation

Start with the original decoded digest. Both the word at 0xfae32c
and the attempted replacement in R0 are distinct aligned addresses
inside the decoded range. Permit only PC 0xcf0168 to repeat the
refused four-byte store in volatile emulator RAM. The page remains
non-executable and becomes read-only after that single instruction.
Verify the full image against its original bytes with only that
word replaced, and against a fixed post-store digest, both immediately
and at the stop. This identifies a data write. The meaning of the two
addresses and any subsequent use as pointers remain unverified.

## Shared state

Keep the peer held before WFI. At the first overlapping reads of
0x5bfa0, 0x5bf98 and 0x5bfa4 require four pending bytes apiece and
agreement between primary RAM, live peer RAM and captured peer writes.
No bytes are copied. The primary reaches 0xcf2100, 0xcf20d0, 0xcf1e9c
and 0x48af0 in that order, consistent with the earlier two-core
experiment.

Stop at PC 0x487cc on a read of 0x70938 where the two memories differ.
The totals of 29,004 starts and 9,694 observed accesses include the
refused read. Next identify the peer producer and determine visibility
at this offset in the 0x708a0 record. No SGI delivery, custom execution,
package or hardware acceptance is established.
