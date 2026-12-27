# X-T2 LOAD-109 · Stock peer dispatcher and idle entry

Use [LOAD-108 inputs](2026-12-17-xt2-stock-task.md) privately on
0ef1725765fce126759e1b209fd218bec479d121 plus this change.

```bash
set -o pipefail
python -B -m tools.xt2_fw.shared_wait "$ROM" "$PRIOR" "$PROBE" "$DAT" "$SFDP" "$BODY" "$PL330" "$LZ" --transfer --consumer --app-stack --app-zero --app-data reference --distributor --interface --arguments --consumption --spi --app-timer --app-stop --reload --app-range --app-bytes --decoded --resume-call --peer-entry --peer-data --peer-release --audit-tail --selection --stock-task --peer-selection | sha256sum
```

## Shared input evidence

At the primary refusal at 0xc7461c, resume the peer at 0x400f0.
Capture the last primary guest write to every byte in 37 input
locations, including 17 stack words. Require complete coverage and
live-memory equality before exposing them. This also checks byte
clears that the peer subsequently reads as words. The additional
literal at 0x5bac4 comes from the verified first image. Check every
peer read outside verified code and the count register against this
shadow or a subsequent peer store. Writes remain local to the peer.

Use the serialized primary-only clock from LOAD-107. The peer
samples channel 15 at 208,967 primary starts after restart. The
count remains 271,033 while the primary is held. Rebuild the
[pinned timer comparison](2026-12-17-xt2-app-timer.md) with this
revision. Four Rust tests and all schedule comparisons passed.
The model gives no physical timing or interrupt delivery evidence.

## Stock call

After 299 starts the call at 0x55b74 reaches a refused fetch at
0xcf7c50. Require R4 0x708a0, R3 0xcf7c50, R0 zero, SP 0x10da750
and LR 0x55b78. Recheck the complete decoded image digest and map
only the callback page. The next two starts include a word store at
0x10da74c. Stop before executing the verified ARM WFI at 0xcf7c58.
No interrupt, wakeup or callback return was supplied. The peer never
used imported map registers or an authored task. This result covers
stock execution only. Next follow the primary continuation while the
peer remains suspended and account for any later shared reads.

Four serialized schedules, Unicorn 2.1.4 sorted JSON with newline SHA-256
`f3b602eaf82d4923ad249823ebb73b9e535af15bdbdc3abbebf2dacd0268706f`.
LOAD-9 environment, `python -B -m pytest -q tests/test_xt2_*.py` passed
1,112 tests and 259 subtests with one dependency warning.
