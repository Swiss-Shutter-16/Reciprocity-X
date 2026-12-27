# X-T2 LOAD-122 · Observed entry contracts through peer acknowledgement

Use a3dbe5a84a89a517462208d37e6fe98d155112f1 plus this change.
Append `--crossings` before the pipe in the [LOAD-121
replay](2026-12-17-xt2-peer-ack.md). This analysis reads existing
instruction-start lists after the run. No new hook, mapping, register
assignment or stub participates.

Classify each adjacent pair with exactly one PC in the 4,584,284 bytes
beginning at 0xb51000. Pin the primary sequence as SHA-256 of ordered
little-endian u32 pairs. Count repeated visits. Both cores start at
0xfff00000 and the last starts are the refused stores at 0x49360
and 0x56c74. A start need not retire. A modeled exception can cross
this boundary without a guest branch.

| Lock delay | Primary crossings | Out and back to prior PC + 4 | Peer crossings |
| ---: | ---: | ---: | ---: |
| 2 | 376 | 186 | 2 |
| 32 | 382 | 189 | 2 |

A single 376-edge expectation failed on the longer delay. Each delay
agrees across both flash schedules. The six extra edges form three
additional paired continuations by count. No timing equivalence assumed.

* Primary 0x58bfc enters 0xcf7c60. Six paired excursions precede the
  [observed return](2026-12-17-xt2-app-resume.md) from 0xcf7cec to
  0x58c00. The caller requires continued execution.
* Primary 0x55b74 enters 0xcf8060. There are 180 or 183 more paired
  excursions, followed by 0xcf1ef4 to 0x566d8 with no observed return yet.
* Peer 0x55b74 enters 0xcf7c50. Its WFI at 0xcf7c58 precedes modeled
  IRQ entry at 0x58b58. The peer participates in stock synchronization.

Neither trace starts an instruction in either 0x90000-byte window at
0x2000000 or 0x2e70000. This does not establish free RAM, absent data
accesses or permanent unreachability. The isolated
component parks after its
marker. Substituting it for any of these three entries would discard
observed stock behavior. No supported custom handoff has been found
in this prefix. Next verify service completion and subsequent task
selection before considering any entry contract. The existing hardware
and private-input boundaries remain unchanged.

Unicorn 2.1.4, four schedules, sorted JSON with newline, SHA-256
`eb1a2fe728ff62793f890c01c22e786cac5e7deb98735de80a53e263664d1842`.
LOAD-9 environment, `python -B -m pytest -q tests/test_xt2_*.py`
passed 1,183 tests and 259 subtests with one dependency warning.
