# X-T2 LOAD-145 · First operating conditions response

Use [LOAD-143](2026-12-17-xt2-host-interface.md) with its modeled SD
selection and Unicorn 2.1.4. Button identification
does not establish the wiring of that external input.

```sh
set -o pipefail
python -B -m tools.xt2_fw.host_ready "$ROM" | sha256sum
python -B -m pytest -q tests/test_xt2_*.py
```

Expected sorted JSON with newline, SHA-256
`a6e9b1e883edc8272622a730adc62f79d667f752e4a4d5620c5e0bc4ff7c7905`.

The [reference host](https://github.com/justjake/fujimod/blob/b9528f1c0f36c6e87f0b16d3ebe83f1ccff3d61e/crates/emulator-ip/src/sdhci/host.rs#L757-L774)
supplies the voltage mask and ready high-capacity example. Add busy
and standard-capacity sensitivity controls. Use a fixed two-start
delay from ACMD41 and the same status enable and clear behavior as
LOAD-143. No timing calibration. Each replay checks its earlier path
through the ACMD41 write and the observed command arguments.

| Modeled response | Runs | Response reads | Next attempt | Additional starts |
| --- | ---: | ---: | --- | ---: |
| Busy 0x00ff8000 | 192 | 1 | CMD55 | 39 |
| Standard ready 0x80ff8000 | 192 | 2 | CMD2 | 46 |
| High capacity ready 0xc0ff8000 | 128 | 2 | CMD2 | 47 |

The high-capacity case requires the host support bit, absent after the
CMD8 timeout. The ROM clears completion before reading the response.
Stop before processing the next command. A second CMD55 is consistent
with retry, without establishing a retry limit. CMD2 requests identity.
No identity, storage, transfer, component execution or physical
acceptance was tested. Next compare a delayed ready transition with
the immediate ready path, without attaching storage.
