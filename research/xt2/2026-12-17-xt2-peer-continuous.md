# X-T2 LOAD-84 · Stock peer reaches the reciprocal store

Use [LOAD-82 inputs](2026-12-17-xt2-peer-clear.md) privately on
df05884bdeae63692a152f3602872c6cee35926b plus this change.

```bash
set -o pipefail
python -B -m tools.xt2_fw.peer_wake "$ROM" "$PRIOR" "$PROBE" --compare-dat "$DAT" --peer-stack --shared-timer "$SFDP" --peer-record --peer-serial --peer-bank --peer-send --peer-readback --peer-data --peer-transfers --peer-page --peer-adc --peer-samples "$BODY" --peer-ram --peer-input --peer-result --peer-clear --peer-init --peer-continuous | sha256sum
```

Use the [existing ADC model](2026-12-17-xt2-peer-adc.md) and
declared discovery inputs. The peer reads back 0x03ff0003, writes
2 to control and 1 to power-down. No new sample is supplied.
Check the third record before its marker is overwritten. The
fourth timer read is 105 modeled instructions after the third.
Verify its tag, elapsed interval, new marker and index 0x14.

All 16 cases execute the [predicted store](2026-12-17-xt2-sync-pair.md)
from 0xa50. Record the actual PC, address, width and value from
the guest write callback. Each is a zero word to 0xe988. Detach
the shared page between instructions. The next read at 0xa74
faults on 0xe984 after 12739 or 12789 low starts. The peer starts
from the same reset path as before. No direct entry at the store.

This establishes reachability under serialized fixture assumptions.
The primary ran separately and never
observed this event. Next test visibility using both actual guest
stores, retaining nonzero initial values and the no-peer control.
Hardware coherence, image handoff and component execution remain open.

Unicorn 2.1.4 sorted JSON with newline SHA-256
`5defe08217cae81c058e186df9268b7696fe2dccbcabac02ffc2e171c76bf055`.
LOAD-83 unchanged. In the LOAD-9 environment
`python -B -m pytest -q tests/test_xt2_*.py` passed 982 tests and
259 subtests with one dependency warning.
