# X-T2 LOAD-176 · Button-selected SD startup and first fetch refusal

The owner accepts selective SD startup as the candidate goal. Keep
ordinary power-on as the stock preservation control. Automatic startup
and permanent installation are outside this experiment.

## Public evidence checked December 17

* The [X-T2 page](https://fujimod.com/bodies/x-t2/) and
  [software status](https://fujimod.com/#software) distinguish an
  emulator boot pass from the XPP SD v2 ROM handoff and release
  confirmation in REC. Both latter checks showed “Not run”.
* The [manual](https://fujimod.com/docs/manual/) links a
  [startup page](https://fujimod.com/docs/manual/starting-fujimod/)
  listing X70, X-E2 and X-E2S. For X-T2 retain the specific
  owner report and catalog.
* [FocalUI](https://fujimod.com/docs/sdk/focal/) describes UI components.
  [Dev Tools](https://fujimod.com/dev-tools/) describes the camera console.
  [Recovery](https://fujimod.com/recovery/) describes a separate recovery
  workflow. None supplies the missing execution trace. No device was used.

## Offline observation

Reproduce the 64 completed one-sector [LOAD-173](2026-12-17-xt2-host-short.md)
cases with Unicorn 2.1.4. Preserve the original ROM prefix digest through
the control write. Permit one transaction using the LOAD-14
reference selection model. Leave the mapping change pending. Make low
memory read-only and non-executable from reset, guard data accesses after
selection and keep the synthetic DMA region non-executable. No instruction
address drives a device response.

All 64 traces executed nine more high-ROM instruction starts with the
same address-sequence SHA-256
`a20b30615b3f87995cde78744a390c2748cbc245292918240dda987a479e5b0e`.
All stopped on a protected four-byte instruction fetch at zero. No
instruction at zero ran. Neither ROM view nor the synthetic marker changed.
The original strict control still refuses the selection transaction.

This extends [LOAD-175](2026-12-17-xt2-host-use.md) from comparing saved
states to observing the attempted destination in a discovery model.
It cannot establish which bytes a real X-T2 presents there. No SD
payload, substitute branch or executable overlay was supplied. Next
verify the relationship between low memory and DMA storage from
independent model evidence before attempting to interpret the fetch.

## Reproduction

Use the private ROM, header and original DAT referenced by LOAD-160.

```sh
set -e -o pipefail
d=$(mktemp -d)
trap 'rm -f "$d/status" "$d/volume" "$d/names" "$d/header" "$d/gates" "$d/ready" "$d/rescan" "$d/first" "$d/short" && rmdir "$d"' EXIT
python -B -m tools.xt2_fw.host_read_status "$ROM" > "$d/status"
python -B -m tools.xt2_fw.host_volume "$ROM" "$d/status" > "$d/volume"
python -B -m tools.xt2_fw.host_names "$ROM" "$d/volume" > "$d/names"
python -B -m tools.xt2_fw.host_header "$ROM" "$d/names" "$HEADER" > "$d/header"
python -B -m tools.xt2_fw.host_gates "$ROM" "$d/header" "$HEADER" "$DAT" > "$d/gates"
python -B -m tools.xt2_fw.host_ddr_ready "$ROM" "$d/gates" "$HEADER" "$DAT" > "$d/ready"
python -B -m tools.xt2_fw.host_rescan "$ROM" "$d/ready" "$HEADER" "$DAT" > "$d/rescan"
python -B -m tools.xt2_fw.host_first_dma "$ROM" "$d/rescan" "$HEADER" > "$d/first"
python -B -m tools.xt2_fw.host_short "$ROM" "$d/first" "$HEADER" > "$d/short"
python -B -m tools.xt2_fw.host_select "$ROM" "$d/short" "$HEADER" | sha256sum
python -B -m pytest -q tests/test_xt2_*.py
```

Sorted JSON with newline, SHA-256
`97b5748492c4b4ea97cc70c75f20a7388b7c90f428acc0d38fabdcd7c4e6a5b9`.
The suite passed 1,647 tests and 259 subtests with one dependency warning.
