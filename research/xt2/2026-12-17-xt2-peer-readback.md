# X-T2 LOAD-73 · Port readback and the attempted RAM store

Use [LOAD-72](2026-12-17-xt2-peer-send.md) private inputs and controls.
Base refreshed to c43983e4a7b774dc73b7511e14313db0d8fee64f.

```bash
set -o pipefail
python -B -m tools.xt2_fw.peer_wake "$ROM" "$PRIOR" "$PROBE" --compare-dat "$DAT" --peer-stack --shared-timer "$SFDP" --peer-record --peer-serial --peer-bank --peer-send --peer-readback | sha256sum
```

FujiMod b9528f1c0f36c6e87f0b16d3ebe83f1ccff3d61e,
crates/emulator-xpp/src/serial.rs lines 373–435. With no endpoint
or declared replies the reference returns the last send word, or
0xff when configured idle. Compare both in separate Python replays.
The guest reads the resulting register, reads zero from receive,
disables the port and restores GPIO bank 12 latch bit zero.
Close serial and protect the record page after the disable.

All schedules have the same 1430 low instruction starts and 232 stack
accesses through a refused word store from 0x7b8 at 0x1bc18. The
attempted value equals the selected readback in each case. The values
differ. Neither path establishes the physical device response or a
release of the primary wait. Next follow both values into the stock
RAM data flow without assuming either matches a real endpoint.

Unicorn 2.1.4 sorted JSON with newline SHA-256
`aae10e16beaec8c16845e05ede0105414761a54b0e09fab2271058f41fd43adc`.
LOAD-72 digest unchanged. LOAD-9 environment,
`python -B -m pytest -q tests/test_xt2_*.py` passed 869 tests and
259 subtests with one dependency warning.
