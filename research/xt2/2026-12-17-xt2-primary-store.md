# X-T2 LOAD-111 · Primary guest initialization

On 3063af3088163924ec18b6339be8086e2468981a plus this change, use the
[LOAD-110 private replay](2026-12-17-xt2-primary-task.md) with
`--primary-store` appended before the pipe. Unicorn 2.1.4, four schedules,
sorted JSON with newline, SHA-256
`b51d54352cf18ae048c75740adcd26f9b8fea6991136f2c1cad56834e8da19a4`.
LOAD-9 environment, `python -B -m pytest -q tests/test_xt2_*.py` passed
1,119 tests and 259 subtests with one dependency warning.

## Observations

The refused store was zero. Resume at that same instruction with three
new writable data pages. Keep the peer stopped before WFI and retain
the LOAD-110 guard against stale peer reads. No new initial RAM values
are accepted. The primary clears the last two words at 0x10042b0 and
0x10042ac in descending order from PC 0xcf1ddc. PC 0xcf2d88 clears
2,133 words from 0x1002158 through 0x10042a8 in ascending order.
Check all 6,501 region writes by address and width in the access trace,
the complete clear sequence including values, and each final byte
against the guest write history and a fixed region digest.

All schedules agree on 147,000 instruction starts and 19,139 memory
accesses. Two modeled clock reads return zero at relative starts 6,532
and 6,547. There are no new timer samples. The next fetch at 0xc739a0
is refused. Trace that page under the same decoded-image and memory
checks. This does not demonstrate IRQ delivery, a custom component
entry, a package or physical acceptance.
