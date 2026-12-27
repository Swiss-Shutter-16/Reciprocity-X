# X-T2 LOAD-83 · Stock initialization and third peer record

Use [LOAD-82 inputs](2026-12-17-xt2-peer-clear.md) privately on
dd7ac220e112678d51600316b3ce5ee9a680840f plus this change.

```bash
set -o pipefail
python -B -m tools.xt2_fw.peer_wake "$ROM" "$PRIOR" "$PROBE" --compare-dat "$DAT" --peer-stack --shared-timer "$SFDP" --peer-record --peer-serial --peer-bank --peer-send --peer-readback --peer-data --peer-transfers --peer-page --peer-adc --peer-samples "$BODY" --peer-ram --peer-input --peer-result --peer-clear --peer-init | sha256sum
```

Verify LOAD-82 state before the first overwrite. Check the eight
initialization stores as a digest of consecutive little-endian
(PC, address, width, value) u32 tuples. They include two halfwords
at 0x1bc9c and 0x1bc9e and end with a zero word at 0x1bc8c from
0xa1c. Verify the final 1 KiB region and the unchanged sender page.

The peer reads index 0x12, samples timer 15 again 871 modeled
instructions after the second sample, stores that interval from
the original epoch at 0x1bbac, replaces the marker at 0x1bba8
and writes a new marker at 0x1bbb0. After index advance to 0x13
protect the ADC page. All 16 cases stop at 0x89b8 on a refused
word read at 0xfff19000 after 12637 or 12687 low starts.

Next compare against the existing continuous ADC model, retaining
the declared sample limitations. No additional ADC response here.
No observed release of the primary or transfer to an image.

Unicorn 2.1.4 sorted JSON with newline SHA-256
`676ba7e0efdf9c6c577e43bb722ec9ebe25cbfea1f079d897e13a8e463a696ae`.
LOAD-82 unchanged. In the LOAD-9 environment
`python -B -m pytest -q tests/test_xt2_*.py` passed 970 tests and
259 subtests with one dependency warning.
