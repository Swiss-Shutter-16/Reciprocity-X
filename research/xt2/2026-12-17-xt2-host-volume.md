# X-T2 LOAD-154 · Root cluster selection

Use the [partition experiment](2026-12-17-xt2-host-address.md) and
Unicorn 2.1.4. Select the first four and last four pinned LOAD-150
rows to sample timing extremes, both pad values and both capacity
profiles. Cross early and late buffer readiness with both partition
starts. For each combination regenerate and check the partition
request trace before serving any volume bytes.

Use the [formatter geometry](https://github.com/justjake/fujimod/blob/b9528f1c0f36c6e87f0b16d3ebe83f1ccff3d61e/crates/emulator-storage/src/fat.rs#L493-L501)
pinned in LOAD-152. Supply a
synthetic FAT32 parameter block with 512-byte sectors, 64 sectors
per cluster, 32 reserved sectors and two 1024-sector FATs. Omit
jump code, FAT contents and files. Change only the root cluster
field between the two populated cases. Monitor all four transfers
including the shifted final copy. Stop before serving the next sector.

| Partition start | Root cluster 2 requested sector | Root cluster 3 requested sector |
| ---: | ---: | ---: |
| 2048 | 4128 | 4192 |
| 4096 | 6176 | 6240 |

All 64 populated trials reached the predicted root address.
High capacity used the sector number and standard capacity used
512 times that value. CMD8 and capacity remain paired. All 32
zero-filled controls reached a reset attempt. This establishes
address selection under the modeled SD inputs. Directory parsing,
file loading, real button mapping and custom execution remain open.
Next supply only an empty directory sector and observe the boundary.

```sh
set -e -o pipefail
prior=$(mktemp)
trap 'rm -f "$prior"' EXIT
python -B -m tools.xt2_fw.host_read_status "$ROM" > "$prior"
python -B -m tools.xt2_fw.host_volume "$ROM" "$prior" | sha256sum
python -B -m pytest -q tests/test_xt2_*.py
```

Sorted JSON with newline, SHA-256
`6bf99057b4c2b0485ddb7a6824a4868ebf44fdf7d734694663390de06a53318a`.
The suite passed 1,503 tests and 259 subtests with one dependency warning.
