# X-T2 4.41 stock DAT outer inventory (XT2-DAT-2)

**Evidence class:** direct static observation of the exact original `FWUP0010.DAT` in Codex Cloud scratch. This is an outer-header and whole-file identity result, not an extracted-unit, loader, emulator, packaging or camera result. The DAT stays outside Git. Claude Cloud owns the separate minimal-component and handoff work in PRs #480/#481.

Input identity was independently established by XT2-DAT-1: 53,543,964 bytes; SHA-256 `dd02ec5a862cf0e6f03a519a600ed99435efa442848249945b13ca6d78fabb25`. The independently authored `tools.xt2_fw.dat_inventory` streams that file once, verifies both values, and parses only its 532-byte outer header. The field locations/type classification were cross-checked against the public [FujiHack patcher](https://github.com/fujihack/patcher/blob/0e81431c32f2fc908d9626d255e1d758ebfe8a79/patcher.js), which is GPL-3.0; **no upstream implementation code was copied**. The public startup map is from the pinned [FujiMod catalogue](https://github.com/justjake/fujimod/blob/83bb91438ca8bb0fda9d0bfdfa90e15ac0911494/catalog/firmware/xt2/4.41/application-startup.generated.json); it is supplied at runtime, not committed here.

Observed header facts: outer type 4; version words `0x4` and `0x41` (display 4.41); seven generic eight-digit model-code entries; declared checksum `0x183d5d15`; terminal word `1`; payload begins at file offset `532` and spans 53,543,432 bytes. No serial or calibration data appears in this compact report. The checksum **was not validated**: a simple sum of payload bytes modulo 2³² (`0x460cf684`) and a sum of byte complements (`0xe7c40f74`) both differ from the declared word. Those two naive interpretations are ruled out; the actual integrity rule is unresolved.

The pinned public startup map identifies the same whole-file SHA-256 and declares **nine images**. The inspector reports `startup_map_firmware_identity: match` and `startup_map_images_unverified: 9`. It does **not** find their encoded offsets, decode their payloads, compare their decoded hashes, or show that a loader enters any component. The reported outer payload offset is not a runtime address or section boundary.

Reproduce with the unchanged original held outside Git and a separately downloaded copy of the public map:

```sh
python -B -m tools.xt2_fw.dat_inventory /private/FWUP0010.DAT \
  --startup-map /private/application-startup.generated.json
python -B -m pytest -q tests/test_xt2_dat_inventory.py tests/test_xt2_segment_map_parity.py
python -B -m tools.doc_check
```

Authored fixture tests cover valid header/identity, malformed fields, truncation, mismatched hash/size, startup-map identity and output that omits paths and payload bytes. **Next:** a separately scoped unit extractor/decoder would need a validated section-table format and private-data custody. The current outer inventory alone cannot establish segment parity or an installable X-T2 update.
