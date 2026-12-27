# X-T2 LOAD-108 · Stock task execution and peer slot publication

Use [LOAD-107 inputs](2026-12-17-xt2-primary-selection.md) privately on
0fcdfd64d635327fee4a8c54ffb9159bfea33ada plus this change.

```bash
set -o pipefail
python -B -m tools.xt2_fw.shared_wait "$ROM" "$PRIOR" "$PROBE" "$DAT" "$SFDP" "$BODY" "$PL330" "$LZ" --transfer --consumer --app-stack --app-zero --app-data reference --distributor --interface --arguments --consumption --spi --app-timer --app-stop --reload --app-range --app-bytes --decoded --resume-call --peer-entry --peer-data --peer-release --audit-tail --selection --stock-task | sha256sum
```

## Continue the unmodified call

Retain the register checks and fetch refusal from LOAD-107.
Recheck the entire 4,584,284-byte decoded image. Allow execution on
two more verified pages, 0xcf8000 and 0xcf1000. The primary begins
at 0xcf8060. Without further data visibility the first schedule
stopped at 0xcee914 on the 541st start.

The controller fill covers the
additional four words at 0x116f39c, 0x116f398, 0x116f3a4 and 0x116f3a0.
Require completed controller state, untouched words, zero contents
and exact first-read order. A first-schedule control with only the
first two words reached an unmapped write at 0x10da374. Add a
non-executable page there with the same byte provenance checks,
without permitting reads from unwritten locations by default.

## Stock records and selection

The guest stores at 0x4bf90 and 0x4bfbc set two record fields.

| Record | Number at +0xcc | Callback at +0xe4 |
| --- | --- | --- |
| 0x70750 | 0x87 | 0xcf7c50 |
| 0x708a0 | 0x88 | 0xcf7c50 |

The peer slot at 0x5bfb8 receives two zero writes at 0x48a6c,
each followed by a read of zero. At 0x450b8 the primary writes
0x708a0. Hold the peer until the primary's call at 0xcf8100 stops
at a refused fetch of 0xc7461c. Check the live records, then expose
only the guest-written slot to the waiting peer. The same ten
starts that previously looped now reach 0x400f0. No record contents
are yet shared with the peer. Neither callback execution nor an
interrupt follows from this observation.

All four schedules yield 14,730 primary starts, 5,126 data operations
and 466 guarded decoded data reads. This verifies stock initialization
under serialized visibility. It establishes no custom registration,
backup equivalence or physical behavior. Next verify the record and
stack state needed by the peer before any further shared reads.

Unicorn 2.1.4 sorted JSON with newline SHA-256
`176f1f97e91ce5a34d19e84f8a71a1d96b4237966a0484d09397e373fbc8035c`.
LOAD-9 environment, `python -B -m pytest -q tests/test_xt2_*.py` passed
1,108 tests and 259 subtests with one dependency warning.
