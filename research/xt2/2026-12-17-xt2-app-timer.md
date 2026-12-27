# X-T2 LOAD-96 · Channel 15 sample and stop request

Use [LOAD-95 inputs](2026-12-17-xt2-app-spi.md) privately on
84e6eed7b80705fa28ab29cd7666e8da021feba6 plus this change.

```bash
set -o pipefail
python -B -m tools.xt2_fw.shared_wait "$ROM" "$PRIOR" "$PROBE" "$DAT" "$SFDP" "$BODY" "$PL330" "$LZ" --transfer --consumer --app-stack --app-zero --app-data reference --distributor --interface --arguments --consumption --spi --app-timer | sha256sum
```

Replace only the earlier channel reuse observer for this window.
Keep the running timer, its original epoch and the one-tick-per-primary-
instruction-start convention. That convention counts retried starts
and excludes peer time. It makes no prediction about physical time.

The 22nd start from 0x5ab58 reads 0xfff1a1f0 at 0x5ab9c. Validate
the decrementing count against 0xffffffff minus elapsed ticks.
The same helper previously accessed the distributor with a different
base. The address distinguishes them.

| Schedule order | Epoch | Elapsed at read |
| --- | ---: | ---: |
| 1 | 84422 | 379616 |
| 2 | 84422 | 379744 |
| 3 | 84466 | 380015 |
| 4 | 84466 | 380143 |

All schedules reach a refused 0x7fff0000 store to 0xfff1a000 at
0x5ab54 on start 49. Check 22 ordinary memory operations including
nine stack reads. The protection fault is recorded separately.

## Independent model comparison

Use the same pinned FujiMod source root as LOAD-32. Only the two
external Rust files below are required for the standalone check.

```bash
set -eu
d=$(mktemp -d)
cp tools/xt2_fw/timer_probe/{main.rs,Cargo.lock} "$d/"
cp tools/xt2_fw/timer_probe/Cargo.toml.in "$d/Cargo.toml"
cp "$FROOT/crates/emulator-xpp/src/timer.rs" "$FROOT/crates/emulator-xp4-io/src/interval_timers.rs" "$d/"
cd "$d"
sha256sum -c - <<'PINS'
824b9390ca44dd9adfc119b26dd33a0f18048af0d03154387b3a5811965313b5  timer.rs
678e6c40f1168aef6706eda3ce182febcd56ceba7f7a3d6c0ff996b5cc98dee9  interval_timers.rs
PINS
cargo test --locked --offline
cargo run --locked --offline
```

Four Rust tests passed. With the observed setup replayed at relative
time zero, all four samples agree. Applying the request 27 ticks
after the read selects channel 15 alone and freezes it. A clone
omitting the stop counts one further tick at the comparison point.
This is a register-level comparison with no IRQ routing. The stock
guest has yet to complete the store. Next bound that operation and
check its continuation without forcing an interrupt or a return.

Unicorn 2.1.4 sorted JSON with newline SHA-256
`a8dfca016d3135e64cc52176bcc3bc411fa85654e35bc2001fac733c1f28b3ea`.
LOAD-9 environment, `python -B -m pytest -q tests/test_xt2_*.py` passed
1,052 tests and 259 subtests with one dependency warning.
