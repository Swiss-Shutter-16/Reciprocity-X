# X-T2 LOAD-113 · Primary visibility and first refused decoded store in this window

Use c2dbd050d5f3e8572f1f227eaac659058b644c39 plus this change.
Append `--primary-visibility` before the pipe in the [LOAD-112 private
replay](2026-12-17-xt2-decoded-page.md). Unicorn 2.1.4, four serialized
schedules, sorted JSON with newline, SHA-256
`a89f16899de02bd3f6deee2797cc5aed846acc861b644da1c24c07b112092829`.
LOAD-9 environment, `python -B -m pytest -q tests/test_xt2_*.py`
passed 1,126 tests and 259 subtests with one dependency warning.

## Evidence

The isolated controller filled the
range from 0xfb1000 to 0x13d4000 exclusive. Recheck retained completion
registers, the previous initial words and absence of tracked primary
or pending peer stores across both added data pages. Assume fill
visibility for 0x10ae7cc only. The first read at 0xcf46bc sees zero.
The next access at 0xcf46d4 writes that location. Its final value is
one. The second page at 0x1234000 requires guest writes before reads.
There are 65 checked reads across the guarded data model.

Rebuild the [timer probe](2026-12-17-xt2-app-timer.md) at this head.
Four tests and four comparisons passed. With lock delay 2 the reload
and count reads occur at ticks 357709 and 358098 since restart.
Delay 32 shifts both by 30 ticks. The modeled counts are 121902 and
121872 respectively. No IRQ is delivered.

After 457 starts and 178 observed accesses the primary attempts to
change a word at 0xfae32c from PC 0xcf0168. The emulator refuses the
store and verifies the original full decoded digest again. Determine
the word's data role and resulting image invariants before resuming.
This protection is an emulator boundary. No physical memory permissions
or custom entry follow from this observation.
