# X-T2 LOAD-155 · Empty directory reads

Use Unicorn 2.1.4 with the [volume experiment](2026-12-17-xt2-host-volume.md).
Replay all 64 populated cases twice. Verify the stock path digest up to
the first root request. Return a single synthetic sector for up to three
reads of that address. Compare all zeros against one FAT volume label
(attribute 8) followed by zeros. Neither contains any file.

The root buffer starts 40 bytes earlier than the initial sector-zero
buffer. Check each of the 128 port reads and 512 byte stores on every
transfer. Within that buffer the ROM reads 32 consecutive bytes each
time. The table gives byte offsets from the root buffer start.

| Sector | First | Second | Third | Fourth request |
| --- | ---: | ---: | ---: | --- |
| Empty | 0 | 0 | 0 | Same sector |
| Label only | 0 | 32 | 0 | Same sector |

All 128 traces stopped on the deliberately unserved fourth root request.
The evidence supports entry selection sensitive to directory contents.
It does not establish which field controls selection, whether the
search terminates, or whether any file can boot. The model uses
synthetic SD selection with no device attached. Next compare a benign
zero-length ordinary entry against the label and empty controls.

```sh
set -e -o pipefail
d=$(mktemp -d)
trap 'rm -f "$d/status" "$d/volume" && rmdir "$d"' EXIT
python -B -m tools.xt2_fw.host_read_status "$ROM" > "$d/status"
python -B -m tools.xt2_fw.host_volume "$ROM" "$d/status" > "$d/volume"
python -B -m tools.xt2_fw.host_directory "$ROM" "$d/volume" | sha256sum
python -B -m pytest -q tests/test_xt2_*.py
```

Sorted JSON with newline, SHA-256
`4bfdb6482b052a2d57a7322a90d1484f2c27c746410b0ab08a14194b6c1a9715`.
The suite passed 1,509 tests and 259 subtests with one dependency warning.
