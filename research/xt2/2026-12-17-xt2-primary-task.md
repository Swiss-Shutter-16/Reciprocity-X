# X-T2 LOAD-110 · Stock primary clock setup after peer selection

Use [LOAD-109 inputs](2026-12-17-xt2-peer-selection.md) privately on
12ccc1461c9985033620e067b53b2e339eeaa140 plus this change.

```bash
set -o pipefail
python -B -m tools.xt2_fw.shared_wait "$ROM" "$PRIOR" "$PROBE" "$DAT" "$SFDP" "$BODY" "$PL330" "$LZ" --transfer --consumer --app-stack --app-zero --app-data reference --distributor --interface --arguments --consumption --spi --app-timer --app-stop --reload --app-range --app-bytes --decoded --resume-call --peer-entry --peer-data --peer-release --audit-tail --selection --stock-task --peer-selection --primary-task | sha256sum
```

## Continuation

Hold the peer before WFI. Track all 170 distinct bytes written in
the LOAD-109 selection window. Reject primary reads of those bytes
until a later primary store supersedes them. The guard is specific to
this window and does not establish cache coherence.

Recheck the decoded image and allow the pages at 0xc74000 and 0xcef000
to execute. Retain the existing clock controller and channel 15 epoch.
The primary reads the programmed reload at 209,129 primary starts
since restart. Seven count samples span ticks 209,171 through 209,437.
The first and last differ by 266 ticks. No count wrap occurs.
Rebuild the [timer probe](2026-12-17-xt2-app-timer.md) at this revision.
Four Rust tests and all four register comparisons passed.

## Lock sensitivity

The primary reads control at offset 0x30, clears it, programs offsets
0x28 and 0x2c, then sets bit 26 at relative start 514. Status reads
at offset 0x6c begin ten starts later. The earlier ROM clock model
is still active. The delay changes the number of reads before bit 1
appears. The guest never receives an authored completion signal.

| Modeled delay | Status sequence | Starts | Memory accesses |
| ---: | --- | ---: | ---: |
| 2 | 0xb | 550 | 261 |
| 32 | 0x9, 0x9, 0x9, 0xb | 580 | 270 |

Both earlier flash timing variants agree per delay. All paths stop at
0xcf1ddc on a refused four-byte store to 0x10042b0. The next experiment
must account for that store and subsequent reads. This is a stock
model observation. It establishes no physical timer, IRQ delivery,
custom execution or packaging.

Four serialized schedules with Unicorn 2.1.4 produced sorted JSON
including the final newline with SHA-256
`4c4d68bee6f46d9044a5f421fd867e349567248edcabc426b71d93aec763f400`.
In the LOAD-9 environment `python -B -m pytest -q tests/test_xt2_*.py`
passed 1,116 tests and 259 subtests with one dependency warning.
