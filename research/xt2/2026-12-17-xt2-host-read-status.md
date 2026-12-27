# X-T2 LOAD-150 · First read command and data-port boundary

Use [LOAD-149](2026-12-17-xt2-host-width.md) inputs with Unicorn 2.1.4.
Each of 256 starting paths is replayed five times. Require the same
instruction digest and host writes through the first CMD17 attempt.
The [reference host](https://github.com/justjake/fujimod/blob/b9528f1c0f36c6e87f0b16d3ebe83f1ccff3d61e/crates/emulator-ip/src/sdhci/host.rs#L1208-L1213)
combines command completion and buffer readiness. Separate their
timing here as a sensitivity check. The buffer-ready indication is
synthetic. Stop before any data-port read completes.

```sh
set -o pipefail
python -B -m tools.xt2_fw.host_read_status "$ROM" | sha256sum
python -B -m pytest -q tests/test_xt2_*.py
```

Sorted JSON with newline, SHA-256
`07db3dd1d098bf08bbcd374612aacdaf99159a667640ec54f2a3afbad9ba6d70`.

| Mode | Observation | Boundary |
| --- | --- | --- |
| Silent | Status read every six starts | 4096-start budget |
| Command timeout | Clears error and requests command-line reset | CMD17 + 17 |
| Completion without data | Clears completion, reads every seven starts | 4096-start budget |
| Buffer ready after two starts | Clears completion and buffer-ready separately | CMD17 + 25 |
| Buffer ready after 32 starts | Three extra status reads | CMD17 + 46 |

Both ready cases reach a 32-bit read at 0xfff92220 from 0xfff03330.
The reset attempt is refused before side effects. The budgeted waits
establish no physical timeout. No storage attached or bytes returned.
Next measure consumption of a synthetic blank block and compare a
withheld transfer-complete indication. No file lookup or component
entry is established.
