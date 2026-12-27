# X-T2 LOAD-165 · First ROM-driven synthetic DMA read

Combine the [isolated model](2026-12-17-xt2-host-sdma.md) with the
[ROM request](2026-12-17-xt2-host-rescan.md) under Unicorn 2.1.4.
Use header cluster 4 and boot cluster 6 across the 16 input rows,
both directory orders and both finite DDR delays. Check the instruction
path and argument through the original stop. The destination page
remains non-executable. The model supplies a synthetic sector derived
only from its logical sector number. No FFBOOT.BIN bytes are used.

Schedule the command response after two instruction starts. On the
first controller access at or after the modeled data deadline, copy
one block and update the address, count and status before the status
read. The withheld case still receives the command response. DMA
delay and host reset latency are independent.

| Data delay in starts | Runs | Result |
| --- | ---: | --- |
| Withheld | 64 | Status wait through 49,152 starts, page unchanged |
| 2 | 64 | Next request, destination advanced by 512 |
| 32 | 64 | Three extra status samples, next request 21 starts later |

Every completed run acknowledged command and transfer status and
issued a second single-block DMA request. The source advanced by
one sector in both address formats. The host refused that request.
All runs checked the complete page and both ROM mappings. These
observations establish progression under modeled completion. The
guest did not verify the synthetic bytes. No executable loading,
physical RAM validation or component handoff is established.
Next check repeated requests across the first page boundary with
a withheld completion mid-sequence.

## Reproduction

Use the same private inputs as LOAD-160 and the original DAT.

```sh
set -e -o pipefail
d=$(mktemp -d)
trap 'rm -f "$d/status" "$d/volume" "$d/names" "$d/header" "$d/gates" "$d/ready" "$d/rescan" && rmdir "$d"' EXIT
python -B -m tools.xt2_fw.host_read_status "$ROM" > "$d/status"
python -B -m tools.xt2_fw.host_volume "$ROM" "$d/status" > "$d/volume"
python -B -m tools.xt2_fw.host_names "$ROM" "$d/volume" > "$d/names"
python -B -m tools.xt2_fw.host_header "$ROM" "$d/names" "$HEADER" > "$d/header"
python -B -m tools.xt2_fw.host_gates "$ROM" "$d/header" "$HEADER" "$DAT" > "$d/gates"
python -B -m tools.xt2_fw.host_ddr_ready "$ROM" "$d/gates" "$HEADER" "$DAT" > "$d/ready"
python -B -m tools.xt2_fw.host_rescan "$ROM" "$d/ready" "$HEADER" "$DAT" > "$d/rescan"
python -B -m tools.xt2_fw.host_first_dma "$ROM" "$d/rescan" "$HEADER" | sha256sum
python -B -m pytest -q tests/test_xt2_*.py
```

Sorted JSON with newline, SHA-256
`a047fea719dc088bb0c3dd1592d061a55e7b6b4fcf5f8376c0918a121eb727f1`.
The suite passed 1,587 tests and 259 subtests with one dependency warning.
