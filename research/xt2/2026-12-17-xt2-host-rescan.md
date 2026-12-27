# X-T2 LOAD-163 · Second directory search

Use Unicorn 2.1.4 and the [readiness runs](2026-12-17-xt2-host-ddr-ready.md).
Keep the directory identical before and after modeled DDR readiness
within each trial. Replay the pinned header and require the same
instruction path through the original stop. Use at most two additional
root transfers. Check each copy and all 32 byte reads for each entry.
The new record uses the catalog length
of 46,505,984 bytes and cluster 6 or 7. This metadata is synthetic.
No FAT chain or file contents for FFBOOT.BIN are provided.

| Directory | Runs | Observed after header delivery |
| --- | ---: | --- |
| FFSYS.BIN only | 64 | Slots 0 and 1, then another root request |
| Empty FFBOOT.BIN first | 64 | Slot 0, then an unmapped word write |
| Populated FFBOOT.BIN first | 128 | Slot 0, then a DMA read request |
| Populated FFBOOT.BIN second | 128 | Slots 0 and 1, then a DMA read request |
| Cluster 6, never ready, both orders | 64 | No rescan within the instruction budget |

In all populated ready cases the requested sector followed the recorded
cluster in both address formats. The transfer used a single 512-byte
block and system address 0x40000000. The [pinned SD host test](https://github.com/justjake/fujimod/blob/b9528f1c0f36c6e87f0b16d3ebe83f1ccff3d61e/crates/emulator-ip/src/sdhci/host.rs#L2455-L2458)
classifies the command word as DMA. Its source SHA-256 is
`d7821aeb8953e5e0c044ca3e0dd81990985cedc89513557140573f1d2fb15cf2`.
The emulator refused that command. The missing and empty controls
also differ in entry order. Their different stops cannot be attributed
to size alone. Next verify the modeled DMA destination and transfer
accounting independently before supplying any second-file data.
No external RAM, completed transfer or guest handoff is established.

## Reproduction

Use the same private inputs as LOAD-160 and the original DAT.

```sh
set -e -o pipefail
d=$(mktemp -d)
trap 'rm -f "$d/status" "$d/volume" "$d/names" "$d/header" "$d/gates" "$d/ready" && rmdir "$d"' EXIT
python -B -m tools.xt2_fw.host_read_status "$ROM" > "$d/status"
python -B -m tools.xt2_fw.host_volume "$ROM" "$d/status" > "$d/volume"
python -B -m tools.xt2_fw.host_names "$ROM" "$d/volume" > "$d/names"
python -B -m tools.xt2_fw.host_header "$ROM" "$d/names" "$HEADER" > "$d/header"
python -B -m tools.xt2_fw.host_gates "$ROM" "$d/header" "$HEADER" "$DAT" > "$d/gates"
python -B -m tools.xt2_fw.host_ddr_ready "$ROM" "$d/gates" "$HEADER" "$DAT" > "$d/ready"
python -B -m tools.xt2_fw.host_rescan "$ROM" "$d/ready" "$HEADER" "$DAT" | sha256sum
python -B -m pytest -q tests/test_xt2_*.py
```

Sorted JSON with newline, SHA-256
`5b8de355da7b70d38996f8317d51407e6a7c6da070b85e1b69b82c6104a09ec2`.
The suite passed 1,567 tests and 259 subtests with one dependency warning.
