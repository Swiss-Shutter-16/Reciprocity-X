# X-T2 LOAD-162 · Modeled DDR readiness and return to SD

Use Unicorn 2.1.4 and the 64 reference runs from the [write-only
comparison](2026-12-17-xt2-host-gates.md). Replay each through the
first DDR read and require its path digest. Reuse the flash startup
Timing model in stock_ddr.py. The device reflects register writes,
owns the ready bit and measures elapsed instruction starts after
the start store. No guest address or desired path controls readiness.
The three delays are model inputs. Physical timings are unknown.

The observed 384 writes matched the flash projection before one
additional start store. The ROM then read the status register every
three instruction starts. It never used the model's timer registers.

| Settle delay in starts | Runs | Busy samples | Boundary |
| --- | ---: | ---: | --- |
| 2 | 64 | 1 | Root sector request |
| 32 | 64 | 11 | Root sector request |
| Never | 64 | Through budget | 49,152 starts |

The two settling cases each read ready once. Adding 30 starts of
latency added ten busy samples and delayed the next request by 30
starts. In each of the 128 cases the request addressed the same
root sector used before the header transfer. It was left unserved.
The bounded control cannot establish an infinite wait. No external
RAM was mapped. No second file, memory usability, or handoff is proven.
Next serve the same directory on re-read and check which entry the
ROM examines, retaining the never-ready comparison.

## Reproduction
Use the same private inputs as LOAD-160 and the original DAT.

```sh
set -e -o pipefail
d=$(mktemp -d)
trap 'rm -f "$d/status" "$d/volume" "$d/names" "$d/header" "$d/gates" && rmdir "$d"' EXIT
python -B -m tools.xt2_fw.host_read_status "$ROM" > "$d/status"
python -B -m tools.xt2_fw.host_volume "$ROM" "$d/status" > "$d/volume"
python -B -m tools.xt2_fw.host_names "$ROM" "$d/volume" > "$d/names"
python -B -m tools.xt2_fw.host_header "$ROM" "$d/names" "$HEADER" > "$d/header"
python -B -m tools.xt2_fw.host_gates "$ROM" "$d/header" "$HEADER" "$DAT" > "$d/gates"
python -B -m tools.xt2_fw.host_ddr_ready "$ROM" "$d/gates" "$HEADER" "$DAT" | sha256sum
python -B -m pytest -q tests/test_xt2_*.py
```

Sorted JSON with newline, SHA-256
`8a49cc493e1816cb45117e5ecc1fe2e39a7eb87f0fb4b795a750779ac48e3ae8`.
The suite passed 1,556 tests and 259 subtests with one dependency warning.
