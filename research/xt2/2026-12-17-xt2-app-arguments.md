# X-T2 LOAD-93 · Stock application argument copy

Use [LOAD-92 inputs](2026-12-17-xt2-app-interface.md) privately on
70c4178384bee575719e306bec8bda563dd62c5a plus this change.

```bash
set -o pipefail
python -B -m tools.xt2_fw.shared_wait "$ROM" "$PRIOR" "$PROBE" "$DAT" "$SFDP" "$BODY" "$PL330" "$LZ" --transfer --consumer --app-stack --app-zero --app-data reference --distributor --interface --arguments | sha256sum
```

While the primary is suspended, mirror 305 peer stores within
[0x1bb98, 0x1c098). Require equal initial views, equal old bytes on
each transaction, the pinned address and width sequence and equal
final views before continuing the copy. Include repeated writes and
clears. The final source word at 0x1c094 is 3.

All four serialized schedules copy the first 48 words under LOAD-92
checks and then another 320 words in 1,280 instruction starts. Check
the alternating reads and writes, verify that the source remains
unchanged and compare all 1,472 bytes at 0x1bad8 and 0x7f4fc. Stop
before executing 0x594e0. Next trace how stock code consumes the copy.

This establishes behavior under the specified visibility model only.
Cache coherence, concurrent timing, an extension entry point and
execution of the custom identifier remain unverified.

Unicorn 2.1.4 sorted JSON with newline SHA-256
`f12c2c1ca6cd759fb6003e4d79f96274f09211f08b91ce6a40340a4bc422dcde`.
LOAD-92 unchanged.
LOAD-9 environment, `python -B -m pytest -q tests/test_xt2_*.py` passed
1,040 tests and 259 subtests with one dependency warning.
