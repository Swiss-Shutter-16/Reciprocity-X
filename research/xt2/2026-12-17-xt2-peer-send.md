# X-T2 LOAD-72 · Disconnected serial2 send

Use the LOAD-39 inputs and serialized replay
on main 885794134c84c87ecabf9fe23e2968ba3bf3ef8f plus this change.
Retain its controls including zero receive. No shared execution clock.

```bash
set -o pipefail
python -B -m tools.xt2_fw.peer_wake "$ROM" "$PRIOR" "$PROBE" --compare-dat "$DAT" --peer-stack --shared-timer "$SFDP" --peer-record --peer-serial --peer-bank --peer-send | sha256sum
```

Unicorn 2.1.4 JSON including newline produced SHA-256
`8b9af37c2cc45a84a2aeda0ad9525f0c78dcb13da4289d1e3313394daf6be8e5`.
Omitting the final flag reproduced LOAD-39 exactly.

FujiMod b9528f1c0f36c6e87f0b16d3ebe83f1ccff3d61e,
crates/emulator-xpp/src/serial.rs lines 373–435, models an immediate
DONE on SEND and ROOM on status reads. Apply those bits once after
the digest-checked send, starting from cleared status. No external
endpoint. This is a small Python model of the source rule. The run
does not invoke that Rust module or establish physical timing.

In every sender schedule the peer reads status 12 once. Protect the
page again between instructions. After 1331 low starts and 195 stack
accesses, the read at 0x89b8 faults on the send register at 0xfff2a060.
The stack includes byte writes within 0x1fc48–0x1fc4e and reads at
0x1fc4b and 0x1fc4c. Require the LOAD-39 prefix and full trace hashes.
No device reply, synchronization release or application entry observed.
Next distinguish the reference register's last-word behavior from idle
readback before attributing any dependence to an attached device.

LOAD-9 environment, `python -B -m pytest -q tests/test_xt2_*.py`
passed 860 tests and 259 subtests with one dependency warning.
