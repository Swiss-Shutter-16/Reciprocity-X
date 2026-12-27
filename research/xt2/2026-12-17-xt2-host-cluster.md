# X-T2 LOAD-166 · ROM reads through a cluster boundary

Use Unicorn 2.1.4 and the [first DMA experiment](2026-12-17-xt2-host-first-dma.md).
Retain all 16 input rows and both finite DMA delays. Fix the header
in the first directory slot and DDR delay at two instruction starts.
Require the prior path digest through the second request. Permit only
the initial 32 KiB of synthetic data, in a separate non-executable
mapping. Keep the original default page size for earlier tests.

| Completion withheld, one-based | Runs | Blocks copied per run | Boundary |
| --- | ---: | ---: | --- |
| None | 32 | 64 | First FAT sector request |
| Block 8 | 32 | 7 | Status wait before page end |
| Block 9 | 32 | 8 | Status wait at next page |

Each operation is a separate single-block read. Check every sector,
destination, count and next address, the full final memory including
the untouched suffix, and both ROM views. Completed sequences crossed
seven internal page boundaries. The first 512-byte read after the
cluster used programmed I/O at partition start plus 32 sectors.
The emulator refused that command. No FAT bytes were supplied.
Withheld runs reached the extended 65,536 instruction-start limit
without another command. This bound cannot establish an infinite wait.

Next compare small synthetic allocation tables with different valid
successors for the first cluster. Check whether the next request follows
the recorded successor. No real second file, executable destination,
memory remap, physical operation or component entry is established.

## Reproduction

Use the same private inputs as LOAD-160 and the original DAT.

```sh
set -e -o pipefail
d=$(mktemp -d)
trap 'rm -f "$d/status" "$d/volume" "$d/names" "$d/header" "$d/gates" "$d/ready" "$d/rescan" "$d/first" && rmdir "$d"' EXIT
python -B -m tools.xt2_fw.host_read_status "$ROM" > "$d/status"
python -B -m tools.xt2_fw.host_volume "$ROM" "$d/status" > "$d/volume"
python -B -m tools.xt2_fw.host_names "$ROM" "$d/volume" > "$d/names"
python -B -m tools.xt2_fw.host_header "$ROM" "$d/names" "$HEADER" > "$d/header"
python -B -m tools.xt2_fw.host_gates "$ROM" "$d/header" "$HEADER" "$DAT" > "$d/gates"
python -B -m tools.xt2_fw.host_ddr_ready "$ROM" "$d/gates" "$HEADER" "$DAT" > "$d/ready"
python -B -m tools.xt2_fw.host_rescan "$ROM" "$d/ready" "$HEADER" "$DAT" > "$d/rescan"
python -B -m tools.xt2_fw.host_first_dma "$ROM" "$d/rescan" "$HEADER" > "$d/first"
python -B -m tools.xt2_fw.host_cluster "$ROM" "$d/first" "$HEADER" | sha256sum
python -B -m pytest -q tests/test_xt2_*.py
```

Sorted JSON with newline, SHA-256
`8748ce523a7cf50dd07f6d76c71133fbd0f0d93f6c6168d05f64cfca2262f5ef`.
The suite passed 1,594 tests and 259 subtests with one dependency warning.
