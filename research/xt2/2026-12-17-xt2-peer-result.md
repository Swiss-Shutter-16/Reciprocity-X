# X-T2 LOAD-81 · Result store, second timer record and RAM clear

Use [LOAD-80 inputs](2026-12-17-xt2-peer-input.md) privately on
aedf2c3342b279fcfe2fc154e6414b1096eb06fa plus this change.

```bash
set -o pipefail
python -B -m tools.xt2_fw.peer_wake "$ROM" "$PRIOR" "$PROBE" --compare-dat "$DAT" --peer-stack --shared-timer "$SFDP" --peer-record --peer-serial --peer-bank --peer-send --peer-readback --peer-data --peer-transfers --peer-page --peer-adc --peer-samples "$BODY" --peer-ram --peer-input --peer-result | sha256sum
```

At the result store verify the prior RAM postconditions before the
second timer record overwrites the first marker. Stock writes zero
at 0x1bc88, repeats the sender bank 1 fixture, reads the updated
index at 0xe980 and samples the same serialized timer epoch again.
The second sample occurs 11737 or 11787 peer ticks after sender age,
depending on ADC duration. Check the guest stores of elapsed ticks,
the digest-pinned tag replacing the marker at 0x1bba0, the new marker
at 0x1bba8 and index advance from 0x11 to 0x12.

All sixteen cases then clear 220 consecutive words from 0x1bc90.
Verify each zero store and the entire cleared region. The next word
store from 0x1d50 faults at 0x1c000 after 12442 or 12492 low starts.
The sender previously stored 3 at 0x1c094. Capture the next page
before extending this comparison. No peer release observed.

Unicorn 2.1.4 sorted JSON with newline SHA-256
`f8aa02a22408ab0eeea095a1d5fffa15726ef1ad193c1ab63b8e8fb1c035b78e`.
LOAD-80 unchanged. LOAD-9 environment,
`python -B -m pytest -q tests/test_xt2_*.py` passed 952 tests and
259 subtests with one dependency warning.
