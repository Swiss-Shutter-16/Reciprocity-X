# X-T2 LOAD-78 · Declared ADC results and serial data reuse

Use the private inputs and pinned FujiMod body catalog from
[LOAD-77](2026-12-17-xt2-peer-adc.md) at
c56c118a3ebbd550498e69cb793951a0214e6d27 plus this change.
BODY denotes catalog/bodies/xt2/body.json at FujiMod
b9528f1c0f36c6e87f0b16d3ebe83f1ccff3d61e. Its declared ADC
samples include ten borrowed channels and two modeled dial settings.
These are discovery inputs with no X-T2 measurement claim.

```bash
set -o pipefail
python -B -m tools.xt2_fw.peer_wake "$ROM" "$PRIOR" "$PROBE" --compare-dat "$DAT" --peer-stack --shared-timer "$SFDP" --peer-record --peer-serial --peer-bank --peer-send --peer-data --peer-readback --peer-transfers --peer-page --peer-adc --peer-samples "$BODY" | sha256sum
```

The added replay supplies the declared samples after continuous start.
All four schedules, two clock assumptions and two serial assumptions
show ten word reads from channels 0–9 with intervening control reads.
At 0x1420 stock stores each value at 0x1bc60 plus four times the
channel index. Require read and store order and verify the array.

The peer reads the first saved serial result at 0x1bc18 from 0x7f0.
The refused word store at 0x19f4 targets 0xf7e8 with that same
model-dependent value. At fixed conversion duration both serial
assumptions match the same instruction and stack access digests.
Low starts total 11223 for 16 steps and 11273 for 64 steps.
Next reconcile the destination page with the primary RAM view
before permitting any guest store there. No synchronized execution
or physical sample inferred.

Unicorn 2.1.4 sorted JSON including newline SHA-256
`b99d1ee25b1a1dc903f3633feea3299254fb0858edd80875e004f7e972a2f619`.
LOAD-77 reproduced unchanged. LOAD-9 environment,
`python -B -m pytest -q tests/test_xt2_*.py` passed 928 tests and
259 subtests with one dependency warning.
