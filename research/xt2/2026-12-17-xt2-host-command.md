# X-T2 LOAD-141 · First stock SD command attempt

Reproduce with the [LOAD-140 inputs and assumptions](2026-12-17-xt2-host-control.md),
Unicorn 2.1.4 and fdefd1e311e200c838e4a930557034fb8b085bf0 plus this change.

```sh
set -o pipefail
python -B -m tools.xt2_fw.host_command "$ROM" | sha256sum
python -B -m pytest -q tests/test_xt2_*.py
```

Expected SHA-256 of sorted JSON with newline
`14228196769f2d8994ea277d814e6b96fbafe46e51e265fe37e532b118801e88`.
LOAD-9 environment passed 1,400 tests and 259 subtests with one dependency warning.

All 16 finite setups at both positive virtual counter rates preserve the
power trace through its refused write. The [pinned XPP wrapper](https://github.com/justjake/fujimod/blob/b9528f1c0f36c6e87f0b16d3ebe83f1ccff3d61e/crates/emulator-xpp/src/sd.rs)
splits timeout and status enable into halfwords. Argument and command
are atomic words. The [SDHCI host](https://github.com/justjake/fujimod/blob/b9528f1c0f36c6e87f0b16d3ebe83f1ccff3d61e/crates/emulator-ip/src/sdhci/host.rs)
distinguishes status enable from signal enable and command completion.
Host source SHA-256
`d7821aeb8953e5e0c044ca3e0dd81990985cedc89513557140573f1d2fb15cf2`.

| Starts after timeout write | Observed operation |
| ---: | --- |
| 0 | Clock low half preserved, timeout field 14, no software reset |
| 2 | Write all ones to status enable |
| 20 | Second present-state read, modeled contact high and inhibit clear |
| 24 | Write zero argument |
| 26 | Attempt command word zero at 0xfff9220c from 0xfff02ec4 |

The zero word encodes CMD0, no response requested and no data phase.
Capture the attempted word and stop before processing. No timeout
progress, status events, interrupts or card responses were synthesized.
The controller records setup writes only. Unsupported reads stop execution.

Next isolate controller completion for a no-response command from
any response by a card. Compare with completion withheld. A real
accepted medium, X-T2 reset inputs, delivery and component entry remain
unverified. No camera operation or packaging follows from this result.
