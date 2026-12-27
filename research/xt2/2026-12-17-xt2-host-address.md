# X-T2 LOAD-153 · First partition-address request

Use the LOAD-152 fixtures with
Unicorn 2.1.4. Independently reproduce the two empty-table controls
through the third request per input. Require the same path to that
point for both populated tables. Extend the instruction-start budget
to 32768 for these runs only. Serve identical sector-zero metadata at
each zero address. Stop on any nonzero request or controller reset.

```sh
set -e -o pipefail
prior=$(mktemp)
trap 'rm -f "$prior"' EXIT
python -B -m tools.xt2_fw.host_read_status "$ROM" > "$prior"
python -B -m tools.xt2_fw.host_address "$ROM" "$prior" | sha256sum
python -B -m pytest -q tests/test_xt2_*.py
```

The stock ROM requests sector zero four times. Verify every data-port
read and the corresponding 512 byte stores for each copy. The third
copy is followed by reads at offsets 82 and 83. The fourth destination
moves forward 32 bytes. Relative to that destination, the ROM reads
the 16 bytes of the first partition entry. The monitor includes the
extra 32 bytes for the fourth copy.

| First partition start | High-capacity CMD17 argument | Standard-capacity CMD17 argument |
| ---: | ---: | ---: |
| Empty table | Reset attempt | Reset attempt |
| 2048 | 2048 | 1048576 |
| 4096 | 4096 | 2097152 |

Moving the partition changes the fifth request by the corresponding
number of sectors or bytes. Capacity is paired with the earlier CMD8
outcome in these runs, so this comparison alone cannot isolate the
individual influence of those two inputs. No partition data, directory,
executable or boot candidate is supplied. This establishes a request
for the partition start under modeled SD selection. Next test a
read-only empty filesystem with documented geometry.

Sorted JSON with newline, SHA-256
`297f8fff4c0443f2102c636f979e01ad6bcb9e1be3a459a6c95b1076e5e39432`.
The 1,536 extended trials include 1,024 partition-start requests
and 512 resets. The full suite passed 1,494 tests and 259 subtests
with one dependency warning.
