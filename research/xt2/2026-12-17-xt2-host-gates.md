# X-T2 LOAD-161 · SD startup writes match the flash projection

Replay [header delivery](2026-12-17-xt2-host-header.md) in Unicorn 2.1.4.
The pinned [XPP reset model](https://github.com/justjake/fujimod/blob/b9528f1c0f36c6e87f0b16d3ebe83f1ccff3d61e/crates/emulator-xpp/src/resets.rs#L281)
places gate controls on this page (source SHA-256
`bc1ed739de1aafb2f50cae43e57dd73a5a8b9569aaa44d7e0b43d224f313ff83`).
The meaning of individual bits at offset 0xd0 remains unverified.
Reuse the existing flash model's restricted bus recorder for this
word and seven write-only ports. Keep reads at those offsets refused.
This option is off by default. No response depends on guest PC or
the expected data. Only the verifier uses the private update projection.

Check each prior trace through its original stop, the complete request
list, extent order and final SRAM bytes. Compare ordered address/value
pairs separately for the port and DDR streams with the stock projection
from the verified original 4.41 DAT. Retain the modeled power read of
zero after 384 stores. Stop on the first protected DDR read.

| Input | Runs | Port writes per run | DDR writes per run | Nonzero DDR values |
| --- | ---: | ---: | ---: | ---: |
| Reference | 64 | 8 | 384 | 241 |
| All zeros | 64 | 0 | 384 | 0 |

The reference matched every projected pair. Its DDR trace SHA-256 is
`f8eb7f8fde2a434b3533bc806f4b56cbdb599fdc90ab1dc10d5b3341bbb26af2`.
The ROM reached the protected read 1,989 instruction starts beyond the
selector stop. Zero controls retained their previous path and stop.
This verifies the register programming sequence in the model.
Controller readiness, working DRAM and second-file delivery remain open.
Next compare polling under the existing bounded timing model with a
never-ready control. Keep both cases explicitly modeled.

## Reproduction

Use the same private inputs as LOAD-160 and the original DAT.

```sh
set -e -o pipefail
d=$(mktemp -d)
trap 'rm -f "$d/status" "$d/volume" "$d/names" "$d/header" && rmdir "$d"' EXIT
python -B -m tools.xt2_fw.host_read_status "$ROM" > "$d/status"
python -B -m tools.xt2_fw.host_volume "$ROM" "$d/status" > "$d/volume"
python -B -m tools.xt2_fw.host_names "$ROM" "$d/volume" > "$d/names"
python -B -m tools.xt2_fw.host_header "$ROM" "$d/names" "$HEADER" > "$d/header"
python -B -m tools.xt2_fw.host_gates "$ROM" "$d/header" "$HEADER" "$DAT" | sha256sum
python -B -m pytest -q tests/test_xt2_*.py
```

Sorted JSON with newline, SHA-256
`b6437ddecf9f143a97dd8c6ff6cf89671aa21c5f27f008dcfbecf701d3f26d4a`.
The suite passed 1,552 tests and 259 subtests with one dependency warning.
