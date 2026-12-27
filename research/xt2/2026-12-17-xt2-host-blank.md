# X-T2 LOAD-151 · One blank sector

Use [LOAD-150](2026-12-17-xt2-host-read-status.md) inputs and Unicorn
2.1.4. The first command below produces a reusable metadata report.
The second verifies its exact digest before parsing and independently
runs the ROM from reset for every trial.

```sh
set -e -o pipefail
prior=$(mktemp)
trap 'rm -f "$prior"' EXIT
python -B -m tools.xt2_fw.host_read_status "$ROM" > "$prior"
python -B -m tools.xt2_fw.host_blank "$ROM" "$prior" | sha256sum
python -B -m pytest -q tests/test_xt2_*.py
```

Expected sorted JSON with newline, SHA-256
`9913be4cf12e97bd113ad724e0d8e9999c00848ddb73a84b575689519ddf2c62`.
The suite passed 1,477 tests and 259 subtests with one dependency warning.

The [reference FIFO](https://github.com/justjake/fujimod/blob/b9528f1c0f36c6e87f0b16d3ebe83f1ccff3d61e/crates/emulator-ip/src/sdhci/host.rs#L1291-L1303)
returns one word per read and signals enabled transfer completion
after byte 512. Supply only a uniform synthetic sector, with no other
media or executable input. Keep the prior path digest through the
first attempted data-port read. Allow 8192 instruction starts to
observe behavior after the earlier 4096-start cutoff.

Each of 512 buffer-ready prefixes was replayed three times. All runs
read 128 words, one every 11 starts, and stored 512 individual bytes
in ascending order in emulated SRAM. Check every store including its
value, width, position and time. The host never fills SRAM directly.

| Fill | Completion | Runs | Observation |
| --- | --- | ---: | --- |
| Zero | Delivered | 512 | Last two bytes read, then controller reset attempt |
| Erased (0xff) | Delivered | 512 | Same boundary |
| Zero | Withheld | 512 | Wait through budget, no CPU read of the buffer |

In the completed cases the ROM clears completion and reads offsets
510 and 511 at 3468 and 3473 starts after the first port access. Stop
before the reset write at +3544. These observations alone establish
neither the purpose of the two reads nor any supported image layout.
No second block, component entry or hardware acceptance is demonstrated.
Next compare a documented, unmodified reference filesystem fixture
with the blank baseline, keeping the fixture offline and non-executable.
