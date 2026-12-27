# X-T2 LOAD-160 · Header delivery into SRAM

Use Unicorn 2.1.4 and the [first sector model](2026-12-17-xt2-host-extent.md).
Use the first and last eight rows of the pinned LOAD-157 report.
They span both capacity profiles, readiness modes, partition starts
and root clusters. Some timing inputs covary with capacity. Cross
the two directory positions and two starting clusters with either
2,048 zero bytes or the exact private reference.
The CLI requires the pinned header digest. The internal zero control
is generated in memory. No executable file or physical storage is used.

Raise the instruction-start ceiling for this experiment to 49,152.
The earlier 32,768 limit cut off the transfer. Respond to at most four
reads from the designated extent. Check the observed command sequence,
all 128 data-port reads per sector and final equality of the 2,048
bytes at SRAM base 0xfff0d000. Do not preload the destination.
Instruction counts and fault locations are post-run checks.

| Input | Trials | DDR writes | Stop |
| --- | ---: | ---: | --- |
| Zeros | 64 | 384 per trial | First protected DDR read |
| Pinned header | 64 | 0 | Selector-page write at 0xfff0a0d0 from 0xfff0049c |

Both inputs arrived in SRAM. Zero controls reproduced the ordered
zero projection. The existing selector guard stopped each reference
trace on an unsupported four-byte write. No DDR read response was
provided. This establishes delivery and input-dependent behavior
under the model. Header validation, initialized DRAM, second-file
loading, component execution and physical acceptance remain open.
Next check documented selector semantics and bound any write-only
observation before considering register responses.

## Reproduction

```sh
set -e -o pipefail
d=$(mktemp -d)
trap 'rm -f "$d/status" "$d/volume" "$d/names" && rmdir "$d"' EXIT
python -B -m tools.xt2_fw.host_read_status "$ROM" > "$d/status"
python -B -m tools.xt2_fw.host_volume "$ROM" "$d/status" > "$d/volume"
python -B -m tools.xt2_fw.host_names "$ROM" "$d/volume" > "$d/names"
python -B -m tools.xt2_fw.host_header "$ROM" "$d/names" "$HEADER" | sha256sum
python -B -m pytest -q tests/test_xt2_*.py
```

Sorted JSON with newline, SHA-256
`1d87f2eac3fb55cbb5c9708ae820e8412f5ec75c0910e6659fd21122e1f84dca`.
The suite passed 1,547 tests and 259 subtests with one dependency warning.
