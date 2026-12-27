# X-T2 LOAD-156 · Ordinary zero-length entries

Use Unicorn 2.1.4 and the [directory experiment](2026-12-17-xt2-host-directory.md).
Run five fixtures for each of its 64 populated volume inputs. Every
ordinary file has the archive attribute, zero starting cluster and
zero length. No data sectors are supplied. The shared verifier checks
the three transfers, the 32 byte reads per entry and the fourth
request after execution. It never directs the guest to an entry.

| Root contents | Entry offsets in bytes | Instruction starts from first port read to next request, standard capacity |
| --- | --- | ---: |
| Empty | 0, 0, 0 | 2028 |
| NIKONMOD label | 0, 32, 0 | 1679 |
| NIKONMOD ordinary file | 0, 32, 0 | 1694 |
| README.TXT | 0, 32, 0 | 1694 |
| README.TXT and NOTES.TXT | 0, 32, 64 | 1694 |

Add one instruction start in the high-capacity profile. These are
emulated instruction counts, with capacity and CMD8 outcome paired.
Changing only byte 11 from 8 to 32 increased the first interval by 15.
The two single-file names produced identical instruction paths for
each matched input. Adding the second entry advanced selection to the
third slot. All 320 trials requested the same root sector again.

These observations establish directory traversal under the virtual
SD model. They do not identify the file sought or prove file loading.
Next compare the observed search with documented, unchanged stock
media metadata before attempting any file delivery.

```sh
set -e -o pipefail
d=$(mktemp -d)
trap 'rm -f "$d/status" "$d/volume" && rmdir "$d"' EXIT
python -B -m tools.xt2_fw.host_read_status "$ROM" > "$d/status"
python -B -m tools.xt2_fw.host_volume "$ROM" "$d/status" > "$d/volume"
python -B -m tools.xt2_fw.host_entry "$ROM" "$d/volume" | sha256sum
python -B -m pytest -q tests/test_xt2_*.py
```

Sorted JSON with newline, SHA-256
`7b27a1f80494f074e887a16253281932bab14dc905133e836a151546d83be9f2`.
The LOAD-155 report digest reproduced unchanged. The suite passed
1,514 tests and 259 subtests with one dependency warning.
