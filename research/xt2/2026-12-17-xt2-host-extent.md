# X-T2 LOAD-159 · First file sector request

Use Unicorn 2.1.4 and the documented names
with the [write-only DDR monitor](2026-12-17-xt2-host-ddr.md). For each
of the 64 inputs, test FFSYS.BIN in slot zero and after a zero-length
FFBOOT.BIN. Use the private header's documented length of 2,048 bytes.
Compare a lone FFBOOT.BIN with that same synthetic length as a name
control. This is deliberately much smaller than the recovery RAM image.

Choose starting clusters 4 and 5, distinct from both modeled roots.
Change only the selected record's first cluster and length relative
to the zero-length case. Moving the file by one cluster changes only
the starting cluster field between paired trials. The host refuses
the requested file sector. It supplies no file data or FAT chain.

| Partition start | Cluster 4 sector | Cluster 5 sector |
| ---: | ---: | ---: |
| 2048 | 4256 | 4320 |
| 4096 | 6304 | 6368 |

High capacity uses sector units. Standard capacity uses byte addresses.
Require identical instruction paths for each cluster pair and unchanged
prior request sequences up to the new request. The scan control must
retain the full zero-length path digest. Reject any DDR write or power
offset-zero read. The capacity profiles still have paired CMD8 outcomes.

## Reproduction

```sh
set -e -o pipefail
d=$(mktemp -d)
trap 'rm -f "$d/status" "$d/volume" "$d/names" && rmdir "$d"' EXIT
python -B -m tools.xt2_fw.host_read_status "$ROM" > "$d/status"
python -B -m tools.xt2_fw.host_volume "$ROM" "$d/status" > "$d/volume"
python -B -m tools.xt2_fw.host_names "$ROM" "$d/volume" > "$d/names"
python -B -m tools.xt2_fw.host_extent "$ROM" "$d/names" | sha256sum
python -B -m pytest -q tests/test_xt2_*.py
```

All 256 FFSYS.BIN cases requested the predicted first file sector.
The 128 FFBOOT.BIN controls continued the directory scan. Changing
cluster and length together relative to an empty file does not
isolate length as a trigger. The paired populated records do
establish that the first request follows the cluster. Successful
delivery, consumption and handoff remain unverified. Next compare
a read-only zero-filled transfer with the pinned header reference
under the same stop-on-read DDR model.

Sorted JSON with newline, SHA-256
`bf0c5a79e95285bd67586d45f6a50eeb37eb865b54d99e909389a587c23028fb`.
The suite passed 1,539 tests and 259 subtests with one dependency warning.
