# X-T2 LOAD-107 · Stock primary dispatcher call

Use LOAD-106 inputs privately on
1ec8488cb3e17c43a8abb0ee791847ad1b2805f7 plus this change.

```bash
set -o pipefail
python -B -m tools.xt2_fw.shared_wait "$ROM" "$PRIOR" "$PROBE" "$DAT" "$SFDP" "$BODY" "$PL330" "$LZ" --transfer --consumer --app-stack --app-zero --app-data reference --distributor --interface --arguments --consumption --spi --app-timer --app-stop --reload --app-range --app-bytes --decoded --resume-call --peer-entry --peer-data --peer-release --audit-tail --selection | sha256sum
```

## Count and memory

Hold the peer at 0x400c8. Resume the primary at 0x400f0 after the
LOAD-106 audit ends. The primary samples channel 15 at 0x56ddc,
194,013 primary starts after the [restart](2026-12-17-xt2-app-reload.md).
With the existing one-tick convention the count is 285,987. Rebuild
the [pinned timer comparison](2026-12-17-xt2-app-timer.md) using this
revision. All four Rust tests and the four schedule comparisons pass.
No expiry, physical timing or delivery of interrupts is assumed.

Recheck all three initialized regions before allowing the 11 accesses
in the first 68 bytes at 0x10c000. Retain the guest-written shadow
and compare reads and final contents. The guard on the decoded task
stack at 0x10d9000 verifies 38 reads, including restored words from
before the selection window. The primary never accesses the peer
slot at 0x5bfb8 during these 836 starts and 337 data operations.

## First task call

Observe the record during the full primary application replay.
The stores at 0x4bfbc and 0x4bfdc set the callback and argument.
Require the same words on reads at 0x55b6c and 0x55b70. The call at
0x55b74 attempts a fetch at 0xcf8060. Require this refusal, R4
0x709f0, R3 0xcf8060, R0 zero, SP 0x10d9f40 and LR 0x55b78.
This reproduces the earlier dispatch observation
using the live ROM contexts and verified timer sample. No instruction
at the target ran. Next verify the decoded page and observe the stock
task's dependencies. This call alone establishes no supported custom
entry, complete boot or device behavior.

Unicorn 2.1.4 sorted JSON with newline SHA-256
`5594acc22da1ed743acc8f49997b2aad00f9b8caf3897975649d104f017c3da0`.
LOAD-9 environment, `python -B -m pytest -q tests/test_xt2_*.py` passed
1,103 tests and 259 subtests with one dependency warning.
