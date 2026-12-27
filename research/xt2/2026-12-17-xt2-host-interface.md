# X-T2 LOAD-143 · Interface condition and capacity request

Ordinary power-on and the modeled SD selection are separate cases.
The normal flash trace provides
no demonstration that switching on the camera invokes this sequence.
The discovery reset supplies reference
inputs to unmodified ROM. Actual X-T2 SD selection remains unverified.

Use [LOAD-142](2026-12-17-xt2-host-completion.md) on
18bd0cb0f92b52ce003d1614f927a7921bfa3226 plus this change, Unicorn 2.1.4.

```sh
set -o pipefail
python -B -m tools.xt2_fw.host_interface "$ROM" | sha256sum
python -B -m pytest -q tests/test_xt2_*.py
```

Sorted JSON with newline, SHA-256
`305ec7c97abd506ea92e2ff033ad41f90f47306d8f444f8da08857ac563a0efd`.
In the LOAD-9 environment 1,415 tests and 259 subtests passed with one
dependency warning.

Each of 64 finite prefixes branches into three simulated outcomes.
Stop at CMD55 first, then replay through its modeled completion and
require an identical path through the CMD55 attempt. No storage attached.
The [reference SDHCI model](https://github.com/justjake/fujimod/blob/b9528f1c0f36c6e87f0b16d3ebe83f1ccff3d61e/crates/emulator-ip/src/sdhci/host.rs)
supplies idle-state command semantics and status masking. Two instruction
starts model event latency, including delivery of the timeout flag.
This has no physical timing interpretation.

| CMD8 model | CMD55 argument | ACMD41 argument | Starts from CMD8 through next two attempts, excluding CMD8 |
| --- | --- | --- | ---: |
| Completion with echo 0x1aa | 0 | 0x40100000 | 73 |
| Completion with altered echo 0x1ab | 0 | 0x40100000 | 73 |
| Command timeout | 0 | 0x00100000 | 74 |

The two completion paths have identical instruction digests in each
pair. No response register read occurs before the ACMD41 attempt.
Only the timeout path omits bit 30, the host capacity support flag.
CMD55 models the idle APP_CMD indication. Stop before processing ACMD41.
No conclusion follows about later checks, medium acceptance, component
loading or execution. Next distinguish busy and ready operating-condition
responses without any sector data.
