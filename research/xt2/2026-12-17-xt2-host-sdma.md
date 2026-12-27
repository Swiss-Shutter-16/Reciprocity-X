# X-T2 LOAD-164 · Isolated SDMA accounting

The [ROM rescan](2026-12-17-xt2-host-rescan.md) stopped at the DMA
command. This experiment does not run guest instructions. It checks
a proposed first-page model against the observed request geometry and
a separate synthetic memory fixture. It cannot establish completion
on a physical device or that the ROM accepts modeled status.

## Model sources

The pinned [XPP wrapper](https://github.com/justjake/fujimod/blob/b9528f1c0f36c6e87f0b16d3ebe83f1ccff3d61e/crates/emulator-xpp/src/sd.rs#L110)
enables the DRAM alias. Source SHA-256
`4373be59e9439ad3a959bf611077d8b37f3bf2b3703287b8dabb964ca7e56473`.
The [SD host](https://github.com/justjake/fujimod/blob/b9528f1c0f36c6e87f0b16d3ebe83f1ccff3d61e/crates/emulator-ip/src/sdhci/host.rs#L625-L644)
checks bounds at physical DRAM offset zero but retains 0x40000000 for the ROM transfer. See LOAD-177.
Its [accounting](https://github.com/justjake/fujimod/blob/b9528f1c0f36c6e87f0b16d3ebe83f1ccff3d61e/crates/emulator-ip/src/sdhci/host.rs#L1228-L1274)
advances the address and decrements the remaining count.
Source SHA-256
`d7821aeb8953e5e0c044ca3e0dd81990985cedc89513557140573f1d2fb15cf2`.

Use a separate non-executable page at the alias. CPU address zero
continues to show the ROM. No low-memory remap is assumed.
Restrict the fixture to a single aligned 512-byte read per command.
At completion the model reports status 3, zero remaining blocks and
a system address advanced by 512. These are model outputs. Timing,
interrupt delivery and guest acknowledgement remain untested.

## Reproduction with Unicorn 2.1.4

```sh
set -e -o pipefail
python -B -m tools.xt2_fw.host_sdma "$ROM" | sha256sum
python -B -m pytest -q tests/test_xt2_*.py
```

Two partitions, two starting clusters and both address formats yield
eight runs of eight independent commands. The first command uses
the previously observed address. The seven additional positions are
synthetic coverage through the end of the 4 KiB page. Each of the 64
steps checks the whole page and both ROM views. Tests also check that
invalid requests leave memory unchanged. No card or file data enters
the page. Next test only the first synthetic read against the ROM
with an uncompleted control and no executable destination.

Sorted JSON with newline, SHA-256
`cdefb0f451c66c46965e1c4e487c3fe21e233aa5fe58e338d6eb184e249d601b`.
The suite passed 1,583 tests and 259 subtests with one dependency warning.
