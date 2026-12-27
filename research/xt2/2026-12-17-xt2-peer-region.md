# X-T2 LOAD-125 · Peer region and modeled end of interrupt

Use 8b88315f66b8949481f9aa3e2bd4d8517b6ab445 plus this change.
Rebuild the GIC probe at this
revision. Append `--peer-region` before the pipe in the [LOAD-124
replay](2026-12-17-xt2-peer-dispatch.md).

The second initialized region begins at 0x12c004. The peer reads
halfwords at offsets 28 and 30. Check primary bytes against the
initialized region shadow and peer bytes against the selection history.
Only the latter halfword differs. Require its single pending peer store
at 0x56e60. Copying the primary bytes here would lose that change.
Track subsequent peer region writes without publishing them back.
The timer and halfword reads at 0x56d70 and 0x56d88 consume the
peer's own preceding writes. The primary remains paused.

The guest restores its IRQ frame registers and uses the reference
CBAR observation at 0x49330. At 0x49338 require exactly one four-byte
write at interface offset 0x10 with the previously acknowledged token
zero. Independently replay the retained controller history through
that completion. Require the active word to change from one to zero
and no next interrupt on either core. Eight offline Rust tests passed.

56 starts and 23 data accesses reach 0x58af8 with SP 0x81fd4.
Next check architectural return against the saved peer snapshot.
Controller completion alone does not establish task resumption,
physical timing, custom entry or package acceptance.

Unicorn 2.1.4, four schedules, sorted JSON with newline, SHA-256
`9d0763857b9e2e2357e5e6df42167e12d1566b94e2fc529c31564b720e66f490`.
LOAD-9 environment, `python -B -m pytest -q tests/test_xt2_*.py`
passed 1,206 tests and 259 subtests with one dependency warning.
