# X-T2 LOAD-116 · First modeled periodic edge

Use ab0d7ea34a97dd8989eca490d1e727500307d2de plus this change.
Rebuild the [timer](2026-12-17-xt2-app-timer.md) and
GIC probes at this revision with
the pinned external sources. Run both offline and use the new GIC
binary as PROBE. Append `--timer-expiry` before the pipe in the
[LOAD-115 replay](2026-12-17-xt2-peer-publish.md).

## Basis and limitations

At FujiMod b9528f1c0f36c6e87f0b16d3ebe83f1ccff3d61e,
`catalog/soc/xpp/blocks/interval-timer.json` (SHA-256
`e967c74460af67a561fafe070447f51a6591537a6ccae80d099b8670659555c2`)
assigns output channel15 to line 63 based on X-T20 and GFX 50R
evidence. The [stock X-T2 configuration](2026-12-17-xt2-app-spi.md)
enables that line. This supports a model assumption. Physical wiring
and elapsed time remain unverified. Keep the serialized primary clock
from LOAD-96, excluding peer time. The XPP board model in
`crates/emulator-xpp/src/board.rs` (SHA-256
`53d94ed1d87bd5e4af50e80afb779ae310fbdef71179c4c03fe94e06fa2f66bc`)
drives a high then low transition for each emitted timer line.

## Comparisons

The standalone timer check compares each schedule with and without
the route. Count zero at tick 480000 precedes reload to 479999 at
480001. Only the routed branch emits line 63, once. Next expiry is
960001. Separately replay the 37 retained controller transactions.
Require both cores quiet before the modeled edge, pending bit 31 in
the second distributor word afterwards and eligibility only on core 0.
No acknowledgement read or exception entry occurs.

One additional stock instruction with no data access brings the
primary to tick 480001. Check the IRQ mask, ARM SVC state, vector
configuration and base. Resume PCs are 0x590e0 and 0x590e8 for delays
2 and 32. The vector would be 0x58b58. Next verify banked exception
entry and the stock vector before accepting any handler effects.

Unicorn 2.1.4, four schedules, sorted JSON with newline, SHA-256
`1359a16cc1f23ca000cc00c9c2b3a5236249662ef32b76b493476442024f26d2`.
Four timer and eight GIC Rust tests passed. LOAD-9 environment,
`python -B -m pytest -q tests/test_xt2_*.py` passed 1,144 tests and
259 subtests with one dependency warning.
