# X-T2 LOAD-123 · Peer System stack

Use 6e6c30d8d974c7bbb560ba38bc028e2350a42395 plus this change.
Append `--peer-system-stack` before the pipe in the [LOAD-122
replay](2026-12-17-xt2-stock-crossings.md). The crossing inventory
ends before this continuation as in LOAD-122.

The primary remains paused at 0x49360. Require both copies of 0x7f0c8
to be zero before retry. Permit writes to the peer page for the single
instruction at 0x56c74. Check the sole store against the original
refused halfword and restore read-only permissions. Verify the peer
value and unchanged primary copy. This serialized model does not
establish when another core can observe the store.

The peer restores eight words previously written on its IRQ stack.
At 0x406b8 it switches from IRQ to System mode with banked SP 0x81000.
No register is supplied by the harness. The guest writes two words
at 0x80ff8 and two at 0x80ff0. Guard System stack reads against the
guest write history. Check the additional executable page at 0x4c000
against both the verified DAT image and the current primary page.

There are 25 starts including the retry and 13 data accesses. Stop
at 0x4c3e8 with SP 0x80ff0 and LR 0x58ae0. A discovery read hook
identified 0x5c5a4 there. Verify that word's producer before use.
No peer completion, custom execution, packaging or physical claim.

Unicorn 2.1.4, four schedules, sorted JSON with newline, SHA-256
`6286e6c4c46677127533f79e0cc74ccdc65a93038934cea37d7c79fba5e24716`.
LOAD-9 environment, `python -B -m pytest -q tests/test_xt2_*.py`
passed 1,190 tests and 259 subtests with one dependency warning.
