# X-T2 LOAD-168 · Transfer across a fragmented cluster boundary

Use Unicorn 2.1.4. Match each [LOAD-167](2026-12-17-xt2-host-fat.md)
instruction prefix through the request for block 65. Keep the same
synthetic controller, reference contact model and pinned private header.
Extend the non-executable DMA window to exactly 64 KiB for this experiment.
The default page and earlier single-cluster window retain their bounds.
Allow 81,920 instruction starts to include the slower DMA cases.
The only instruction source remains the pinned ROM.

| Chain | Completed | Withheld at block 65 | Next FAT sector relative to partition |
| --- | ---: | ---: | ---: |
| 6 to 7 | 32 | 32 | 32 |
| 6 to 19 | 32 | 32 | 32 |
| 6 to 130 | 32 | 32 | 33 |

For each completed run check all 128 single-block transactions, both
ROM mappings and the complete concatenation of sector markers. The
second cluster starts at `0x40008000` in all three cases. The ROM asks
for the FAT sector again even when the entry lies in the previous
sector. Refuse this next request. The cross-sector case checks the
index calculation independently of a repeated first-sector response.

For each withheld run require an unchanged first cluster, a zero second
half and the status wait through the instruction ceiling. This bounds
the observed wait and makes no prediction of a hardware timeout.

This covers 65,536 of 46,505,984 declared bytes with synthetic data.
No complete stock file, execution handoff or camera behavior is proven.
The prior provenance audit identifies
the declared length as a pre-edit RAM reference (1,419 full clusters
plus 8,192 bytes). The upstream modified file would span 1,486 full
clusters plus 100 bytes. Neither length proves a stock card layout.
Extending this simulation to either length cannot establish file
identity. Next prioritize an authorized unchanged stock input and
a separately measured loader contract. No modified media were built.

## Reproduction

Use the same private inputs as LOAD-160 and the original DAT.

```sh
set -e -o pipefail
d=$(mktemp -d)
trap 'rm -f "$d/status" "$d/volume" "$d/names" "$d/header" "$d/gates" "$d/ready" "$d/rescan" "$d/first" "$d/cluster" "$d/fat" && rmdir "$d"' EXIT
python -B -m tools.xt2_fw.host_read_status "$ROM" > "$d/status"
python -B -m tools.xt2_fw.host_volume "$ROM" "$d/status" > "$d/volume"
python -B -m tools.xt2_fw.host_names "$ROM" "$d/volume" > "$d/names"
python -B -m tools.xt2_fw.host_header "$ROM" "$d/names" "$HEADER" > "$d/header"
python -B -m tools.xt2_fw.host_gates "$ROM" "$d/header" "$HEADER" "$DAT" > "$d/gates"
python -B -m tools.xt2_fw.host_ddr_ready "$ROM" "$d/gates" "$HEADER" "$DAT" > "$d/ready"
python -B -m tools.xt2_fw.host_rescan "$ROM" "$d/ready" "$HEADER" "$DAT" > "$d/rescan"
python -B -m tools.xt2_fw.host_first_dma "$ROM" "$d/rescan" "$HEADER" > "$d/first"
python -B -m tools.xt2_fw.host_cluster "$ROM" "$d/first" "$HEADER" > "$d/cluster"
python -B -m tools.xt2_fw.host_fat "$ROM" "$d/cluster" "$HEADER" > "$d/fat"
python -B -m tools.xt2_fw.host_chain "$ROM" "$d/fat" "$HEADER" | sha256sum
python -B -m pytest -q tests/test_xt2_*.py
```

Sorted JSON with newline, SHA-256
`d1a393a4e1f8a848fd0d6273bbf4dadaf2388d1fe7cdf23ed8e09a22cbf6c318`.
The suite passed 1,613 tests and 259 subtests with one dependency warning.
