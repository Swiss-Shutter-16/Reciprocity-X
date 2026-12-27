# X-T2 LOAD-119 · Resumed primary requests SGI0

Use 45877db1cd9ccc37eb8607ffce97af7e06b07a54 plus this change.
Rebuild the GIC probe at this
revision. Append `--primary-resume` before the pipe in the
[LOAD-118 replay](2026-12-17-xt2-irq-ack.md).

Require the original interrupted register snapshot at tick 480341.
Both clock delays leave the maintenance loop and reach 0xcf2044
once before the next SGI request. No new timer sample occurs.
Both flash schedules agree for each delay.

| Lock delay | Starts | Ordinary accesses | Request tick |
| ---: | ---: | ---: | ---: |
| 2 | 214582 | 142 | 694923 |
| 32 | 214612 | 142 | 694953 |

The reference CBAR observation at 0x49358 precedes a protected store
at 0x49360 to 0xffff1f00. The request word is 0x010f0000, agreeing
with BOOT-11 under the retained
high CBAR convention. The primary remains at the refused store.

Reconstruct all 37 prior transactions and the modeled timer edge,
acknowledgement and completion. In a separate controller replay,
a zero target list with filter zero leaves both cores quiet. With the
guest request, only core 1 becomes eligible for SGI0 and its pending
source byte identifies core 0. Eight Rust tests passed.

The peer has been held before WFI. Next verify the peer's actual IRQ
mask, wait and exception state. No claim of wake, delivery, physical
timing, custom execution or package acceptance.

Unicorn 2.1.4, four schedules, sorted JSON with newline, SHA-256
`409d8643891667d628039083c6a9ed7becba7b0b7c5dc43e390bee285b539762`.
LOAD-9 environment, `python -B -m pytest -q tests/test_xt2_*.py`
passed 1,161 tests and 259 subtests with one dependency warning.
