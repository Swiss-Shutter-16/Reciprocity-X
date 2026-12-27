# X-T2 LOAD-148 · Selection and block length

Use [LOAD-147](2026-12-17-xt2-host-identity.md) and Unicorn 2.1.4.
Take its patterned identity with R6 0x45670500 for all 128 starting
paths. Check identical starts through the CMD7 attempt before extending.
The [reference host](https://github.com/justjake/fujimod/blob/b9528f1c0f36c6e87f0b16d3ebe83f1ccff3d61e/crates/emulator-ip/src/sdhci/host.rs)
checks the upper address bits and models a 512-byte ROM block length.

```sh
set -o pipefail
python -B -m tools.xt2_fw.host_selection "$ROM" | sha256sum
python -B -m pytest -q tests/test_xt2_*.py
```

Sorted JSON with newline, SHA-256
`ae374cfb24aae1a63d8d73ec0a83de5eda6664cb5ec13b2b8e3a95087c22aea0`.
1,452 tests and 259 subtests passed with one dependency warning.

Model command completion or timeout after two instruction starts.
Represent busy release by the enabled transfer-complete status bit.
No electrical line or physical timing is simulated. No present-state
read occurs during the observed status wait. Delay zero denotes the
command timeout control. Null denotes withheld transfer completion.

| Delay from CMD7 | Status observations | Stop | Starts after CMD7 |
| --- | --- | --- | ---: |
| 2 | Both bits, then transfer only | CMD16 | 32 |
| 32 | Command, four zero reads, transfer | CMD16 | 60 |
| Withheld | Command then zero reads | Budget | 4096 total |
| Timeout | Error then clear | Reset request | 61 |

For both finite cases, replay again with the same path through CMD16.
All 256 extensions accept argument 512, then stop at CMD55 with the
full previous address reply as argument 28 starts after CMD16. The
ROM explicitly clears each completion bit. The two wait controls
distinguish missing transfer completion from a command timeout.

Next verify the application command following CMD55. No blocks,
storage, physical input or custom component were supplied.
