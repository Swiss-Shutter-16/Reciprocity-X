# X-T2 LOAD-98 · Periodic channel 15 and first range boundary

Use [LOAD-97 inputs](2026-12-17-xt2-app-stop.md) privately on
ead89977094f9e8dbd5619b0fa4d692765469e29 plus this change.
Rebuild the [timer comparison](2026-12-17-xt2-app-timer.md) using
this revision of main.rs and the same two pinned sources.

```bash
set -o pipefail
python -B -m tools.xt2_fw.shared_wait "$ROM" "$PRIOR" "$PROBE" "$DAT" "$SFDP" "$BODY" "$PL330" "$LZ" --transfer --consumer --app-stack --app-zero --app-data reference --distributor --interface --arguments --consumption --spi --app-timer --app-stop --reload | sha256sum
```

After the 91 and 405 starts in LOAD-97, the first read at 0x5ab9c
sees 0x10010. Five read/write pairs leave configuration at 0x10000,
clearing one-shot mode. Require the guest writes to count (480000),
reload (479999), both retained words (zero) and control (0x7fff8000).
The last write at zero-based start 273 selects and starts channel 15.
No more timer accesses occur in this segment. The backing count word
holds the programmed value. Any subsequent read needs the running
model based on the reported primary restart index.

Four Rust tests and all four schedule comparisons passed. At the
refused write the pinned model predicts 479725 ticks remaining on
the count register. Separately, advancing only the model through
expiry reloads 479999. No IRQ route or guest expiry is established.

The four serialized runs share 549 starts, 210 accesses including
the refused write and 60 checked stack reads. At 0x40f70 the guest
attempts a word store at 0x16d010. R5 holds 0x16c014, also present
at 0x5cdb0, 0x5cdcc, 0x5cdc4 and 0x5cdc8. R7 holds 4096 and R3
equals R5 plus R7. The attempted value agrees with R0 and R4.
The address is the final word of this candidate range. Its purpose
is unresolved. Next constrain access to the observed range and
reject any read without prior guest initialization. No extra RAM,
extension entry or physical memory layout is assumed here.

Unicorn 2.1.4 sorted JSON with newline SHA-256
`15ba769691c92c1ff4be9cf6f39ec61a17be422de3207cc94bdb86fc1b4105b6`.
LOAD-9 environment, `python -B -m pytest -q tests/test_xt2_*.py` passed
1,061 tests and 259 subtests with one dependency warning.
