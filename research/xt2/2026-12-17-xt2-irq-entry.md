# X-T2 LOAD-117 · Primary timer IRQ vector

Use c1b94f290d9a0a8e922f7c37b5ab098c22239f77 plus this change.
Append `--irq-entry` before the pipe in the [LOAD-116 replay](2026-12-17-xt2-timer-expiry.md).

## Modeled entry

Require the prior controller result, primary tick 480001, unmasked
ARM SVC state, expected resume address and low ARM vector configuration.
Model exception entry with IRQ mode, IRQ and asynchronous abort masks
set and the interrupted PSR in SPSR_irq. Set LR_irq to the resume PC
plus four and PC to the VBAR-derived vector. Verify R0–R12 unchanged.
This is an explicit model of exception delivery with the LOAD-116
routing assumption. No handler instruction or return is supplied.

## Observed guest

The preexisting banked IRQ SP is 0x81800. The original first image
runs from 0x58b58 through 0x58a78 to 0x402f0. Require guest writes
before reads on the newly mapped IRQ stack page. There are 44 distinct
bytes written and three checked stack reads. The saved PSR at 0x817e0
and exact interrupted PC at 0x817ec match the pre-entry state.
Retain the reference CBAR convention at 0x49320.

After 43 instruction starts and 22 ordinary data accesses, 0x49328
requests a word at 0xffff200c. Stop in the controller hook before
the read completes. Next obtain the token from the retained controller
history and check the guest acknowledgement path. No return from the
handler, custom entry or physical interrupt is established.

Unicorn 2.1.4, four schedules, sorted JSON with newline, SHA-256
`28ded194d69b6b47fafe846941e70b2ac922ce0899f403cfda01e1bd5603d039`.
LOAD-9 environment, `python -B -m pytest -q tests/test_xt2_*.py`
passed 1,149 tests and 259 subtests with one dependency warning.
