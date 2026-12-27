# W19 · Native250 recording integrity

The sealed W14 Reset ZIP preserves all five traced stock compressor instruction windows, including the newly covered control accessors. The same ZIP changes three known JPEG and preview sites. This is static evidence that the compressor code is retained and that the overall still path can behave differently. The data handed to the compressor, its completion, and paired recording remain unverified. The candidate is **offline, nondeployable**.

## Stock boundary and exact ZIP comparison

The [OCF archive](https://github.com/ocf-archive/fujifilm-x-t2-firmware-tools/tree/55d9bc88f8dd604fd28a839d155aacb13b4cf776) labels its DAT 4.65. The prior archive check identifies the DAT as X-T2 4.41 by SHA-256 and the packed ARM streams by decoded hashes. The archive decompiles were read as reference material. No upstream code was imported. The relevant source is `decompiled/stream_01_0x44025c.c/program_all.c`, SHA-256 `0f677df4101fa48b290b5fd771ee15b66891ab184090a68bb4f2c4fdd5a3aa00`.

| Boundary | Static or observed evidence |
| --- | --- |
| Control word `0xfffca000` | The decoded stream shows a writer at `0x015b8d58` and reader at `0x015b8dd8`. The adjacent `0x015b8e14` routine packs `0xfffca004`. The guard now starts at `0x015b8d58`. Static analysis identifies accessors. The first strict fault remains the later `+8` write. |
| Configuration `0xfffca008` | `0x015b8fe4` packs 12 flags and calls the generic writer (store PC `0x0005ab54`). At an isolated caller block `0x015b9818`, the stock code packs `0x00fc0507`. In W6's retained stock L 16:9 Fine+RAW lossless run, CPU0 stopped on that same write with unowned MMIO. The full-run fault identifies the store PC. The isolated test identifies a caller capable of issuing it. |
| Status/results | Stock routines extract fields from `0xfffca040`, `0xfffca044`, `0xfffca04c` and `0xfffca0a4`. The accessors can run with supplied read values. Verified reset/register side effects, descriptor and DMA transfer semantics, compressed CFA output, terminal result fields, interrupt/wake timing, and reuse on a second capture are required for strict emulation. No placeholder device was installed. |
| RAW instruction comparison | Five ranges `0x5ab4c,0x5abac)`, `[0x15b8d58,0x15ba200)`, `[0x166f108,0x166f400)`, `[0x1681c94,0x1681cc0)`, `[0x1683b54,0x1684000)` match the verified stock images in the Reset FFBOOT. The widened range hashes to `7c969ad3b6f3bc0a11a610a18c041b5e315f8296af439dac7062a79c1f97269a`. |
| JPEG and preview comparison | Words at `0x015b2244`, `0x016bbba0` and `0x02a232e8` differ from stock. The first two are in the image at `0x013d4000`. The third is in the image at `0x024b7000`. Existing traces place JPEG table preparation at `0x02a232e8`; the three differences alone do not establish execution or effect on RAF. [JPEG evidence |

The generic store PC maps to inverted DAT offset `0x7adb0` in the raw `0x40000` image. The compressor driver maps to the Method 4 image at `0x013d4000`; `0x015b8d58` is decoded offset `0x1e4d58`, with the packed stream starting at DAT offset `0x44025c`. MMIO has no file offset. [Nine-image map](2026-12-15-xt2-startup-image-set-and-replay.md)

W6's retained error log SHA-256 is `3e8e5a9638dbc4c0c168340ebd09c77eeedddbfe3a24ad23ebe2eb5540124a6b`. The exact W14 input attempt stopped separately: the first attempt did not exit the menu and the retry did not confirm the requested quality or compression pickers. The reported zero counts came from a FAT reader scoped to boot files and `FUJIMOD`. That scan did not inspect `DCIM`. Attribute the MMIO stop to the stock run. The exact W14 attempt does not identify its first capture-device fault. [Phase 2 follow-up](native250-p2-capture.md)

## Capture cases

Run each cell on a fresh boot or identical clean virtual checkpoint. Confirm drive single, effective RAW compression **lossless**, aspect, effective JPEG quality and menu closure before the first shutter action. Ultra Fine needs its provider readback in addition to the underlying stock quality key. Use the same scene, manual exposure, focus and WB. Release the shutter and observe both saves settle before the next press. Recheck the effective mode after applying a confirmed recipe, then take the second repeat without another settings change. Repeat the matrix with a neutral recipe versus a confirmed active Clarity + Grain recipe.

| Quality | Aspect / JPEG reference size | First pair after boot | Repeat 1 after recipe / repeat 2 after release |
| --- | --- | --- | --- |
| RAW + Ultra Fine | L 3:2 / 6000×4000 | Unrun | Unrun / unrun |
| RAW + Ultra Fine | L 16:9 / 6000×3376 | Unrun | Unrun / unrun |
| RAW + Fine | L 3:2 / 6000×4000 | Unrun | Unrun / unrun |
| RAW + Fine | L 16:9 / 6000×3376 | Unrun on W14. Stock lossless control stopped at `0xfffca008`. | Unrun / unrun |

For each shutter event, compare virtual directory deltas before and after write completion. Require exactly one new matched JPEG/RAF stem, no overwrite or orphan, distinct stems across events, full JPEG decode at the expected dimensions and main JPEG quantization matching the observed Fine or Ultra Fine encoder request. Record container hashes, actual byte lengths and JPEG subsampling. For lossless, separately verify RAF compression metadata or payload type with the stock reference and decode the full mosaic with the recorded LibRaw version. Require stock-sized CFA, sample range, and exact decoded-sample equality against an uncompressed twin fed the **same deterministic CFA input**. A same-name pair by itself establishes neither lossless compression nor same-shutter lineage. On a physical camera the sensor samples vary between exposures, so exact mosaic equality belongs to the controlled virtual test. An owner-approved physical run supplies its own file and mode evidence under Stage H.

## Reproduction

WSL Ubuntu 24.04, Python 3.12 with Unicorn 2.1.4, Pillow 13.0.0, rawpy 0.28.0 and LibRaw 0.22.2. Use the pinned W14 ZIP, pinned map and original DAT. Keep receipts in private scratch.

```bash
taskset -c 0-3 prlimit --as=4294967296 -- python -B -m tools.xt2_dj.recording_windows "$DAT" "$MAP" "$RESET_ZIP"
python -B -m tools.xt2_dj.raw_capture_register "$STOCK_ELF"
python -B -m unittest discover -s tests -p test_xt2_dj_lossless_hooks.py
R="$HOME/native250-matrix-dj/recording-pair.ObmX"
python -B -m tools.xt2_dj.recording_pair "$R/full-uncompressed/DSCF0001.JPG" "$R/full-uncompressed/DSCF0001.RAF" --expect-size 6000 4000
python -B -m tools.xt2_dj.recording_pair "$R/wide-uncompressed/DSCF0001.JPG" "$R/wide-uncompressed/DSCF0001.RAF" --expect-size 6000 3376
```

- **Static ZIP comparison:** nine stock images verified, five protected windows equal, three JPEG/preview words different. DAT, map, ZIP, FFBOOT and each compared range are identified by the JSON receipt.
- **Isolated native ARM:** stock ELF SHA-256 `cd8a2925dc880d947a0b09de411df16b8facb827e9a58bbf51c243f20021dcee`. 4,096 pack inputs, 24 rejected inputs and 136 read field checks passed with accessor substitutions. The guard tests passed, including the new control accessors and MMIO base. The extended guard also accepted all 324 hook records in each provenance-pinned W14 role ELF.
- **Host decode of existing uncompressed controls:** both saved Fine+RAW pairs decoded, with different JPEG dimensions as expected and the same visible 6032×4032 mosaic SHA-256 `a8452162781fc37bac7e55d751e3eab6f5a168bfbcc329e309f3d23cb00fa44f`. JPEG hashes are `7ee8f816dec1ed4a7afb189251ecfb83f05f28bfe0c9c6339c31376e555a9f02` and `53e36578c9a45dd9c9beab88912780c5cc044e4c47e4621b08fa560e28997034`, respectively. RAF hashes are `a5c6753524292ed8214431eec33b4c41bd81dcfdfaa80cd178be2a948d5dc6b3` and `9660088386d8ed230000df2254b53a3a6cef6c95e5dc7711bed3c7b6f667a06c`. This reran decoding of saved controls. Stock lossless decode, all repeat cells and physical capture are unrun.
