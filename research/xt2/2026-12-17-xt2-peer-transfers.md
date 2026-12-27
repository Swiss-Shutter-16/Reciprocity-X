# X-T2 LOAD-75 · Disconnected serial loop and buffer consumption

Use [LOAD-74 inputs](2026-12-17-xt2-peer-data.md) privately on
6a1d5ce04135dd05238e9fdf98c44448685c6e45 plus this change.
Keep the peer serialized and use the same disconnected register
assumptions as LOAD-73. No real peripheral or declared replies.

```bash
set -o pipefail
python -B -m tools.xt2_fw.peer_wake "$ROM" "$PRIOR" "$PROBE" --compare-dat "$DAT" --peer-stack --shared-timer "$SFDP" --peer-record --peer-serial --peer-bank --peer-send --peer-readback --peer-data --peer-transfers | sha256sum
```

Each of four schedules with last-word and idle readbacks reaches
the same unmapped instruction fetch at 0xcad4 after 10476 low starts
and 3370 stack accesses. The comparison pins the instruction addresses,
stack access metadata and ordered send digest. Register state and byte
contents can differ. The reference status model exposes DONE and ROOM
only at the checked post-send reads. It does not model wire timing.

* Starting with the previously refused second send, 16 sends yield
  16 low bytes stored from 0x14f0 at 0x1bc20 through 0x1bc2f.
* Require the whole buffer before guest reads. The peer reads offsets
  0 through 14 in order and reads offset 14 again. No observed read
  of offset 15. The next word store from 0x155c writes zero to 0x1bc1c.
* No peer synchronization store observed. Next verify the stock
  mapping of the destination page and follow the actual transfer.
  Do not infer physical endpoint behavior from either disconnected case.

Unicorn 2.1.4 sorted JSON including newline SHA-256
`9fb939a93c2f9fb330904f3b11237942f48f7792d8d425d504c0d008afc113cb`.
LOAD-74 reproduced unchanged. LOAD-9 environment,
`python -B -m pytest -q tests/test_xt2_*.py` passed 899 tests and
259 subtests with one dependency warning.
