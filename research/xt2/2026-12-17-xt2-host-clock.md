# X-T2 LOAD-139 · SD internal clock polling

Use the unchanged [LOAD-138 inputs](2026-12-17-xt2-host-reset.md)
with its modeled contact high, no attached medium and Unicorn 2.1.4.

```sh
set -o pipefail
python -B -m tools.xt2_fw.host_clock "$ROM" | sha256sum
```

Each run reproduces the reset prefix with the original wrapper first.
Require identical starts through the attempted clock enable and a
single presence query. The clock uses only the written controls and
elapsed instruction starts. Its stable bit is read-only. Disabling
the internal clock cancels settling. There are no card replies.

The [pinned XPP wrapper](https://github.com/justjake/fujimod/blob/b9528f1c0f36c6e87f0b16d3ebe83f1ccff3d61e/crates/emulator-xpp/src/sd.rs)
splits the word into halfwords. Only zero upper halfwords occur here.
Reject other timeout or software reset settings. Use the
[reference SDHCI model](https://github.com/justjake/fujimod/blob/b9528f1c0f36c6e87f0b16d3ebe83f1ccff3d61e/crates/emulator-ip/src/sdhci.rs)
as a behavioral reference, SHA-256
`68ccea688df08ad2cca0095e7a02db7c0ee6b74d69b069ce47409cd5bb108c2d`.
Two ticks follow the GFX 50R discovery input. The other timings test
sensitivity. No physical X-T2 timing is inferred.

Across two power delays, two retained-word patterns, two wrapper
latencies and three clock delays, all 24 cases checked the exact
ordered clock reads and writes.

| Clock settling | Status reads | Boundary |
| --- | ---: | --- |
| 2 ticks | 2 | Refused word write at 0xfff92228 |
| 32 ticks | 9 | Same refusal, 28 additional starts |
| Never | 975–989 | Wait through 4096 starts, no subsequent setup |

The finite runs read stable, select the divider and enable the SD
clock before the next host-control write. Stop before consuming that
write. Next verify host controls before modeling any card command.
This is a discovery trace of stock ROM, with no media transfer,
custom entry or camera operation.

Sorted JSON with newline, SHA-256
`a85a68bc84b582daf4c1eb91aa0ea3a17cb9a61b383b697e7bcd72c3414c5266`.
The LOAD-138 digest is unchanged.

Reproduce on d28ee8e636b86e562fe86a0875d47395750e4040 plus this change.
In the LOAD-9 environment, `python -B -m pytest -q tests/test_xt2_*.py`
passed 1,381 tests and 259 subtests with one dependency warning.
