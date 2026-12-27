# X-T2 LOAD-80 · Reuse of two sender GPIO input words

Use [LOAD-79 inputs](2026-12-17-xt2-peer-ram.md) privately on
a2a581afb3d7450ee32aac9d8b4120ce49d9deef plus this change.

```bash
set -o pipefail
python -B -m tools.xt2_fw.peer_wake "$ROM" "$PRIOR" "$PROBE" --compare-dat "$DAT" --peer-stack --shared-timer "$SFDP" --peer-record --peer-serial --peer-bank --peer-send --peer-readback --peer-data --peer-transfers --peer-page --peer-adc --peer-samples "$BODY" --peer-ram --peer-input | sha256sum
```

Capture the sender's original 16-word input buffer from 0x1bad8 at
the peer request. Require the existing all-zero InputScan fixture.
The additional replay assumes the levels remain stable. It supplies
only bank 1 and bank 7 input words at their observed read boundaries.
Bank 12 latch operations still use the original disconnected model.
No real camera GPIO levels are known from this experiment.

After the first table scan the peer reads 0xfff0c054. It reads eight
more byte fields at 28-byte intervals beginning at 0xe98c and accesses
0xea59, 0xea62 and 0xea5c before reading 0xfff0c1d4. It then reads
a byte from 0x1bc1c and the saved serial word from 0x1bc18.
Protect that RAM page between instructions. In all sixteen cases
the next attempted store at 0x824 targets 0x1bc88 with zero.
There were 11642 and 11692 low starts for the two clocks.
Next trace the stock store under this fixture while keeping any
later writes bounded. No primary release or hardware claim.

Unicorn 2.1.4 sorted JSON with newline SHA-256
`72c286480732225f57deb0878ccd3794c3f7ed33543cde82451a8491193a58e4`.
LOAD-79 reproduced unchanged. LOAD-9 environment,
`python -B -m pytest -q tests/test_xt2_*.py` passed 948 tests and
259 subtests with one dependency warning.
