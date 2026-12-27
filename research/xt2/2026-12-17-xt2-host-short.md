# X-T2 LOAD-173 · Short file boundary in the ROM replay

The green LED archive provides
a real file length of 372 bytes. Only that length is used here. Keep
the prior private header, stock ROM and synthetic reference contacts,
controller and timing model. Change only the length field of the
second directory entry relative to the first DMA test. Supply a
synthetic 512-byte marker sector in non-executable memory. No uploaded
payload, real media or additional hardware response is used.

Retain 16 input rows at DDR delay two, both addressing modes included.
For each length compare two finite delays with a withheld completion.

| Length | Completed first DMA | Following boundary | Withheld |
| ---: | ---: | --- | ---: |
| 372 | 32 | Refused control write | 16 |
| 512 | 32 | Refused control write | 16 |
| 513 | 32 | Refused second sector request | 16 |

For completed reads, the entire 512-byte marker was present. The rest
of the page stayed zero. The last 140 bytes are synthetic sector slack
in the 372-byte case. This cannot show how a later stage treats them.
All 48 withheld runs stayed in the status wait through 49,152 starts.

All 64 one-sector cases reached PC `0xfff001f0` and attempted a four-byte
write of 1 to `0xff000000`. This matches the earlier normal control
observation in address, width, value
and instruction location. The observer refuses the access. The two paths
can still differ in memory contents and machine state. No remap effect,
instruction fetch from a loaded file, custom entry or boot is proven.
Next compare state at that common stop before considering any continuation.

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
python -B -m tools.xt2_fw.host_short "$ROM" "$d/first" "$HEADER" | sha256sum
python -B -m pytest -q tests/test_xt2_*.py
```

Sorted JSON with newline, SHA-256
`2ea756a55959897fe33797f1240f2364a4a4845324c1a1a32070433a7974f371`.
The suite passed 1,633 tests and 259 subtests with one dependency warning.
