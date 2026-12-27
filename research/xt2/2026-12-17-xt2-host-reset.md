# X-T2 LOAD-138 · Controller reset and empty-slot control

Use b664895caa058578c954677050501294afbbf60f plus this change, the private LOAD-137 ROM,
Unicorn 2.1.4 and the same discovery inputs. No medium or SD command
response is attached. This experiment isolates the modeled presence
signal from media contents.

```sh
set -o pipefail
python -B -m tools.xt2_fw.host_reset "$ROM" | sha256sum
```

The first refused word write from LOAD-137 issues a reset. Check every
run against the original start sequence through that instruction and
the original bus captures. The wrapper responds only to the actual
write, elapsed instruction starts and explicit contact state. Neither
PC nor a desired next step determines register behavior.

The [reference wrapper](https://github.com/justjake/fujimod/blob/b9528f1c0f36c6e87f0b16d3ebe83f1ccff3d61e/crates/emulator-xpp/src/sd.rs)
(SHA-256 `4373be59e9439ad3a959bf611077d8b37f3bf2b3703287b8dabb964ca7e56473`)
supports a pending reset with a deadline. Borrow the two-tick setting
and register offset from the GFX 50R reference test cited in LOAD-137.
Add a 32-tick sensitivity case and never-complete control.
The [SDHCI host](https://github.com/justjake/fujimod/blob/b9528f1c0f36c6e87f0b16d3ebe83f1ccff3d61e/crates/emulator-ip/src/sdhci/host.rs)
(SHA-256 `d7821aeb8953e5e0c044ca3e0dd81990985cedc89513557140573f1d2fb15cf2`)
supplies the idle Present State interpretation. This is a narrow model
of the wrapper reset and idle contacts only. No full bank reset, device
timing, measured X-T2 card detect or transfer is claimed.

Across two power delays and two retained-word patterns, test each of
three reset latencies and each of three contact conditions (36 runs).

| Reset | Present State input | Observed boundary |
| --- | --- | --- |
| Never completes | All three | 986 or 993 reset reads, zero contact reads |
| Finite | Unsupported | First read refused at 0xfff92224 |
| Finite | Empty | 781, 787 or 792 contact reads through the budget |
| Finite | Present signal only | One read then refused write at 0xfff9222c |

The finite delays produce two and nine reset reads respectively.
The instruction budget is 4096. Budget exhaustion cannot establish
an infinite wait. The next experiment should check the SD host clock
and reset semantics before attempting to model any transfer. Do not
infer card recognition, file access, firmware acceptance or handoff.

Sorted JSON with newline, SHA-256
`05f5a3059ba09e677e1625109238da536db62e4437f7666e7305bf88fefbc275`.
LOAD-137 output unchanged.
LOAD-9 environment, `python -B -m pytest -q tests/test_xt2_*.py` passed 1,368 tests and 259 subtests with one dependency warning.
