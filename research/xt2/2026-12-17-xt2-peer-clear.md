# X-T2 LOAD-82 · Peer clear boundary

Use [LOAD-81 inputs](2026-12-17-xt2-peer-result.md) privately on
c414cdb44bf4c51d38c55a0522383adff3ea4d80 plus this change.

```bash
set -o pipefail
python -B -m tools.xt2_fw.peer_wake "$ROM" "$PRIOR" "$PROBE" --compare-dat "$DAT" --peer-stack --shared-timer "$SFDP" --peer-record --peer-serial --peer-bank --peer-send --peer-readback --peer-data --peer-transfers --peer-page --peer-adc --peer-samples "$BODY" --peer-ram --peer-input --peer-result --peer-clear | sha256sum
```

At the sender checkpoint all four schedules have a zero page at
0x1c000 except the word 3 at 0x1c094. Require that whole snapshot
before exposing the page for writes. In all 16 serialized cases
the stock peer at 0x1d50 writes 36 further zero words after the
first 220. Check the exact addresses, widths and values even though
the tail already contained zeros. The cleared range is
[0x1bc90, 0x1c090). Verify all 1024 bytes and the full sender page.

Protect both pages after the last clear instruction. The next
attempted write is a zero word at 0x1bc90 from 0x1e14 after 12557
or 12607 low starts. Trace that initialization next. No peer
synchronization or image entry established. All prior serialized
timer, disconnected serial and ADC fixture assumptions remain.

Unicorn 2.1.4 sorted JSON with newline SHA-256
`1358ea018c3805fd3d6389f338436c25d0589c1e03d0a2d4d2467e05bb692271`.
LOAD-81 unchanged. In the LOAD-9 environment
`python -B -m pytest -q tests/test_xt2_*.py` passed 966 tests and
259 subtests with one dependency warning.
