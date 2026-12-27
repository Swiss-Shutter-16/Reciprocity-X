# X-T2 LOAD-146 · Delayed SD readiness

Use [LOAD-145](2026-12-17-xt2-host-ready.md) inputs and Unicorn 2.1.4.
For each of 64 timing and control combinations, pair the CMD8 echo
with high capacity and the timeout with standard capacity. Each pair
has five readiness delays, for 640 trials. Each run checks the original
busy path through the second CMD55. No storage, identity or hardware.

```sh
set -o pipefail
python -B -m tools.xt2_fw.host_retry "$ROM" | sha256sum
python -B -m pytest -q tests/test_xt2_*.py
```

Expected SHA-256 of sorted JSON with newline
`5d367aa55bec46f8fcba04d807199ad59b07fda50125a4fd3a7acd667d6589b7`.

Readiness is sampled at request time from elapsed starts since the
first ACMD41. The response is available two starts later. Command
arguments remain unchanged through the retry pairs. Each busy response
leads to CMD55 and ACMD41 at intervals of 39 and 73 starts from the
preceding ACMD41 until the final reset case. The 8192-start budget
allows the slow counter case to reach a boundary. Earlier runs keep
their default of 4096.

| Virtual cycles per start | Last successful delay | Last sampled request | First unsampled request |
| ---: | ---: | ---: | ---: |
| 100000 | 4672 | 65 | 66 |
| 200000 | 2336 | 33 | 34 |

Delays of 1 and 74 yield one and two retries before CMD2. The last
successful delay at each rate also reaches CMD2. One start later,
the final response becomes ready but the ROM omits the response read.
The path digest matches continuous busy through a second wrapper
reset attempt. Stop before accepting reset or processing CMD2.

Across 384 CMD2 and 256 reset boundaries, the number of attempts
varies with virtual counter rate. No physical timeout, behavior after
reset or card identity is inferred. Next investigate identity handling
with explicitly synthetic card metadata and no storage.
