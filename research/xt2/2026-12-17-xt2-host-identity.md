# X-T2 LOAD-147 · Synthetic card identification

Use the [immediate ready inputs](2026-12-17-xt2-host-ready.md) and
Unicorn 2.1.4. Each of 64 setups pairs a CMD8 echo with high capacity
and a CMD8 timeout with standard capacity. Validate both paths through
the CMD2 attempt before comparing six trials per path.

```sh
set -o pipefail
python -B -m tools.xt2_fw.host_identity "$ROM" | sha256sum
python -B -m pytest -q tests/test_xt2_*.py
```

Sorted JSON with newline, SHA-256
`57f3beddf4e24c07dab06ac7e394f218cfe9f8b1d4be19acd96ae9e86af4ed90`.

The [pinned SDHCI model](https://github.com/justjake/fujimod/blob/b9528f1c0f36c6e87f0b16d3ebe83f1ccff3d61e/crates/emulator-ip/src/sdhci/host.rs#L781-L796)
distinguishes identification and address assignment. Model two-start
completion with zero or patterned long response registers. These are
synthetic register values, with no physical identity or wire CRC.
Independently vary the address and lower status in the short reply.

| CMD2 registers | CMD3 response | Boundary | Starts after CMD2 |
| --- | --- | --- | ---: |
| Zero | 0x12340500 | CMD7 | 62 |
| Pattern | 0x12340500 | CMD7 | 62 |
| Pattern | 0x45670500 | CMD7 | 62 |
| Pattern | 0x12340600 | CMD7 | 62 |
| CMD2 timeout | No CMD3 | Controller reset | 67 |
| Pattern | CMD3 timeout | Controller reset | 95 |

All 512 successful cases clear completion and attempt CMD3 with zero
argument. The ROM reads no CMD2 response word, reads CMD3 response
once and writes the entire word as the CMD7 argument. All four
successful instruction paths agree per input pair. The 256 timeout
cases clear error status and attempt reset. Stop before processing
CMD7 or resetting. This does not establish selection, media access,
physical boot or component execution. Next compare selection with and
without busy release, preserving the actual argument.
