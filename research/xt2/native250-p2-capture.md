# W19 Phase 2 · Native250 capture and compressor evidence

W14 Reset remains **offline, nondeployable**. The [Phase 1 report](native250-p1-recording.md) records the stock lossless fault and the uncompressed pair controls. This follow-up isolates stock job staging and separates exact guest input, capture dispatch, device completion and recorded output.

## Compressor staging and completion

The static cross-check used X-T2 4.41 at OCF archive revision `55d9bc88f8dd604fd28a839d155aacb13b4cf776` with the [verified startup mapping](2026-12-15-xt2-startup-image-set-and-replay.md). The core staging and callback functions are in the image mapped at `0x013d4000`. The exact guest comparison is pinned to the W14 ZIP, SHA-256 `f30bcee4fdf72e894675a39a13569e0eef766bdd7c2e87f84201c13dbbba2321`.

| Access and stock functions | Evidence | Missing device behavior |
| --- | --- | --- |
| `+0x000`, `+0x004`, `+0x008`, `+0x100` · `0x015b8d58`, `0x015b8dd8`, `0x015b8e14`, `0x015b8f68`, `0x015b8fe4`, `0x015b95bc` | Driver writes packed controls and reads back the first two words. The `+0x000` reader returns fields at bits 8, 5:4, 1 and 0. Phase 1 isolated packing and retained strict stock trace both witnessed `+0x008 ← 0x00fc0507`. Starts at `0x015b9c34` and `0x015b9dd0` call the control writer. | Reset value, arm/start gating, the initialization write at `+0x100`, which flags latch, and whether startup writes clear retained state. Register readback alone cannot advance the job. |
| `+0x080..+0x0a0`, `+0x104`, `+0x140`, `+0x144` · `0x015b9ac8` and `0x015b9d78` | Native `0x015b9ac8` consumes a 15-word descriptor in isolation. Both synthetic cases issued 11 ordered word writes. The first three were `+0x104`, `+0x140`, `+0x144`. The last two staging inputs at descriptor `+0x34` and `+0x38` were routed to `+0x144` and `+0x140` respectively. The two vectors select `+0x088` or `+0x08c` writes and send a full 32-bit value from descriptor `+0x28` to `+0x09c`. | Direction and unit of each staging word, producer and recipient buffers, address aliases, cache visibility, range/stride, alignment, and valid compression geometry. The descriptor marker was observed at the writer argument and was never dereferenced. |
| `+0x00c`, `+0x010`, `+0x040`, `+0x044`, `+0x04c`, `+0x0a4` · `0x015b9f5c`, `0x015ba060`, `0x015ba164` | The native driver consumes status/result fields and writes a packed mask back to `+0x004`. The `+0x00c` reader extracts individual bits 27 down to 16 and bit 0. The `+0x010` reader extracts bits 19:16 and 13:0 as separate words. The shorter callback reads `+0x0a4` as a whole word. All six read layouts passed with supplied words. | Which status bits represent progress, completion and fault, which acknowledgements clear or mask each source, whether a result means bytes, blocks or another unit, and exact values for both first and subsequent requests. |
| Driver callback and task wake · `0x015b97ac`, `0x015b9c34`, `0x015b9dd0`, `0x01683b54` | The initialization and start paths call `0x00c66ed8` with `0x3d` and register distinct callback targets through `0x00c66ca8`. The higher caller reaches initial setup, starts and waits before later cleanup. | Device-side interrupt source routing, assertion/deassertion and timing relative to DMA visibility, work/output validity, error propagation, and rearm. `0x3d` is a firmware input witness. It has not been equated to a delivered emulator IRQ. |

The isolated trace exercises native code with an observer at the generic writer. It proves the stock CPU's address/value sequence for the two fixture vectors. A device model needs a hardware-side transfer and callback witness, including encoded output that decodes to the same samples as a known uncompressed twin. The observer does not provide those semantics. No placeholder compressor was added.

```bash
taskset -c 0-3 prlimit --as=4294967296 -- python -B -m tools.xt2_dj.raw_capture_register "$STOCK_ELF"
```

The provenance-pinned stock ELF SHA-256 was `cd8a2925dc880d947a0b09de411df16b8facb827e9a58bbf51c243f20021dcee`. Results were 4,096 flag vectors, 24 rejected inputs, two native descriptor vectors with 11 writes each, and 272 read-field cases. The output/result engine and the lossless RAF encoder were unrun.

## Exact W14 input replay

The same W18 virtual-board runner read the pinned ZIP directly from the private repository worktree through a read-only sandbox mount. Virtual REC opened with all 54 recipes at 3,404,000,000 guest instructions. The image-size submenu served as a positive control. With I.Q. open, Right opened IMAGE SIZE, Down moved the **size** selector and Back returned to the parent. The parent then highlighted IMAGE QUALITY and RAW RECORDING in sequence. Neither Right nor MENU/OK produced a picker on either target row in this run. The focused and both post-input frames matched exactly for each row.

| Target | Exact W14 display and result |
| --- | --- |
| IMAGE QUALITY | The parent displayed `F` and the highlighted row remained in the parent. The three sampled frame hashes match `d1ab1ec546c28ada798acfa9c986b384a3871636495a0b1c91f9b0c4cb402b`. Fine+RAW and Ultra Fine+RAW selection remain unverified. |
| RAW RECORDING | The parent displayed `UNCOMPRESSED`. The three sampled hashes match `e2dc3a5cddd045943bdf2be5e265d4dcaf830d975e1dc350344ec0de91401f3a`. Lossless selection remains unverified. |
| Q and shutter | Q updated the menu node and set menu-open to one, with a flat LCD frame. Back returned menu-open to zero. The replay delivered GPIO0.0 low, then GPIO0.1 low at tick `2536389190`, and released both. It completed without strict fault. The 56 original virtual-card inputs verified. The replay records the input edge. It supplies no output inventory or evidence of an exact-guest access to the lossless block. |

An isolated W14 linked provider probe independently checked the seven JPEG request fixtures, including requested Ultra Fine+RAW with supplied underlying stock key 2. For the owned main request the provider selected scale 16 and a 33,786,304-byte capacity. Stock Fine and the unowned preview fixture kept scale 64. These are native linked decisions with a substituted stock getter and synthetic jobs. Neither fixture exercises the W14 menu or produces a JPEG.

```bash
taskset -c 0-3 prlimit --as=4294967296 -- python -B -m tools.xt2_dj.jpeg_retry_check "$W14_RESET_ELF"
```

W14 Reset ELF SHA-256 `50171c05caafbdb10b388635300e8a69426ce940547e55f19def1f6264670438`. Full-guest runner source SHA-256 `96a6d7cf6e4acd845f703b6f8d76cee5d42fb117d7ddf27f57a813d8eebd97ae`, native Python module SHA-256 `292cf28f031fc808c33d71fbd065826e176dd6d9a5081842b80995df336bc071`, scene SHA-256 `ae6db0c6841261d62a2c4c2718c80094cd4f080a5702f1404aee4bda03e9c3bd`, baseline log SHA-256 `64fcc1972788978425c5eff8d95b4d22848ddccbc6d2a972dd030f42a32ae8c5`.

The baseline used a fresh scratch copy of the archived `recording.py` and launcher. The launcher archive path pointed at the worktree's sealed ZIP, and scene, virtual card inputs and pinned runner dependencies were read-only. Run under `systemd-run --user --scope -p MemoryMax=4G taskset -c 0-3` with `RUN_SCRIPT=recording.py bash launch.sh save input`. A preliminary 4 GiB *address-space* limit prevented Unicorn's translator allocation. The memory scope limits resident consumption without blocking the virtual address reservation. The baseline input was:

```text
open menu wait
right-row right wait
down-row down wait
picker right wait
size-back back wait
quality-row down wait
quality-open right wait wait
quality-enter menu wait wait wait
raw-row down wait
raw-open right wait wait
raw-enter menu wait wait
closed-iq back back wait wait
q-open quick wait wait wait
q-close back back wait wait wait
baseline capture
quit
```

## Exact W14 grain request and shutter dispatch

The instrumented clean-card replay used the same strict reset graph and ZIP. It collected first PC entries per core and read stock and linked state. Its watched addresses supplied no input, memory writes or device acknowledgements. The seven input rows from the archived `recipe-test.txt` through `cine-apply` confirmed recipe index 6, 12 applied fields, no partial apply, graininess 2, size 0 and engine 0. Engine 0 is **Stock**, so this is a grain request through the regular recipe UI with the stock grain engine selected. The source scene and both GPIO shutter inputs were the same as the baseline.

| Boundary | Clean-card result |
| --- | --- |
| Guest shutter dispatch | Menu-open was zero throughout half/full. Stock still-execute byte `0x01219381` was zero at half, one after full and zero after release. Full press reached `FM_XppStill_runResize` at `0x02eb90ec`, `FM_XppStill_recRequest` at `0x02eb90dc`, and `FM_GrainReadLook` at `0x02f526c8`. This establishes completed input dispatch to the still request path. |
| Grain admission and row | The offer path reached `0x02eb9dfc`. The portable grain work pin at `0x02f52a30` and row kernel at `0x02eb2124` had zero hits. Portable grain shot and seed values stayed zero. This trace stops at the stock-engine look boundary for portable grain and supplies no stock-grain pixel evidence. |
| JPEG request and save | The first observed `FM_XppStill_encode` at `0x02eb4acc` and stock table preparation at `0x02a232e8` corresponded to **160×120** at scale 64. The observer does not enumerate later requests at the same address on that core. The archive-scoped directory reader did not inspect `DCIM`. |

The clean-card observer used 300 million guest instructions between half and full, 180 million while full was held, and 350 million after release. It ended at tick `3075512749`. The observer SHA-256 was `75cf9d99b079300b0c36349d55b285fa1fa8e535edf5247ae6605880ad1ae22f`, log SHA-256 `e38508a71744683316ccb7952f272eab65acb81487f08bafd00a7f254664e256`, and trace SHA-256 `7ce4760a3ae8743f07cae5b4ee518fc07b4298ddc243d568eff73e3c2fbb0bde`. The virtual settings write after recipe selection left all 56 original files and the initial NOR aperture intact.

### FujiMod-engine control input

A separate strict board uses the same ZIP and a seeded **virtual** FAT settings file with the sole section `{"grain":{"roughness":"strong","size":"small","texture":"fujimod"}}`. This exercises settings load and portable grain with a nominated input. It does not test the Grain Type picker. The public RAW sample is unrelated to this guest's scene.

The seed is one UTF-8 JSON line with a final LF, SHA-256 `63009fb0fc5310939407c4f6a9f0b0d5608772a000aaf107f7bc205651e019a4`. In fresh WSL scratch, copy the archived sparse `card.raw`, use `mcopy -i "$SCRATCH/card.raw@@4194304" "$SCRATCH/grain.json" ::/FUJIMOD/SETTINGS.JSN`, and serialize the nonzero sectors in the W18 runner's sparse format. The resulting virtual card hash was `e3b22cb583c1d2d0b6cbfa8f9685a322007de23a4b600befd817b92dc854bffd`. At admission the runner verifies the seed separately and checks the original 56 card members against the sealed ZIP. The framework used Python 3.14.8, GNU mtools 4.0.43 and reference ROM SHA-256 `632445259ac679bf36281ea3f707b127759e0802bd507ba2b8d5b926492fd59f`.

Use the observer with `RUN_SCRIPT=observe.py bash launch.sh save input` under the same memory scope and CPU affinity as the baseline. The seeded observer SHA-256 was `e54fbe8562eab9dbcd3912e46d67ebb92d8580fd4cf78aa087731d283314d02a`. The action input is `half-shot half-shot`, `full-shot full-shot`, `pair release-shot`, `quit`, one line each. Budgets are 300 million instructions at half, 450 million with full held, and 1.2 billion after release.

The native settings reader reported engine 2 (FujiMod), graininess 2 and size 0 before the shot. The request reached the look reader, still offer, work pin and grain preparation in that order. The first row call at `0x02eb2124` had buffer `0x80000000`, stride 12,000 bytes, width 6,000 and y=0. The provider recorded one applied shot (seed 3,006,074,320), called `FM_GrainRecordApplied` at `0x02f52b94`, then unpinned work at `0x02f52b7c`. The first observed JPEG table request was 160×120 at scale 64. This is a controlled readback, admitted still row and provider completion, with motor/input simulation and native row code. It does not identify an encoded main file. The replay preserved all 56 original virtual-card files and the named seed while keeping the NOR aperture unchanged. Log SHA-256 `7f7dd85403620f8427e8afe0c96a29edc252162849a49a5608a4712188909a71`. Trace SHA-256 `0c299527a15a570bf520c6124e44d1eb7ceb87a2d17643c9ef5c2cc31096215f`.

The older runner's `OUTPUT_PAIRS` tally calls the archive-only FAT reader (`fatread7.py`, SHA-256 `3397b23bb854255d171591f479f1bc5810422543294e0df8171c8fe660e980b5`). That reader recognizes the two boot files and walks `FUJIMOD`. It skips other root entries including `DCIM`. A zero tally from the baseline or either first-entry observer is therefore **output unmeasured**, including the prior Stage H tally. Preserve the package-member integrity check and inventory the full virtual FAT medium separately for capture evidence.

An all-entry diagnostic for the eight JPEG sites was admitted after REC. It ended with exit 1 after the half-press receipt and before a full-press receipt or media export. The error log was empty. A first-entry retry that serialized the full medium at exit terminated before export, leaving empty full-press JSON files and a log with a zero-filled tail. A further launch designed to flush a card snapshot at full press and release ended before starting the guest, and its WSL scratch directory was no longer available. These attempts did not identify a device or JPEG failure. The only JPEG request from the completed seeded run retained in the trace is the first per-core entry, for 160×120, sourced from `0x09ae8000`. That plane differs from the grain row's `0x80000000` buffer. The match to a saved main JPEG remains open.

`tools.xt2_dj.recording_card` inventories the full FAT tree from a retained sparse card. It passed the initial virtual card with no `DCIM` and a diagnostic copy with a known JPEG under `DCIM/100_FUJI`. The copied JPEG matched byte for byte. These cases verify the reader. They do not measure output from the W14 shot.

```bash
python -B -m tools.xt2_dj.recording_card "$POST_CAPTURE_SPARSE" \
  --mtools "$MTOOLS_BIN" --scratch "$PRIVATE_SCRATCH" --output "$NEW_CAPTURE_DIR"
```

The outstanding acceptance cells are a successful W14 main JPEG tied to the grained plane, and Fine+RAW/Ultra Fine+RAW in L 3:2 and L 16:9 with verified lossless mode and first/repeat paired saves. Neither incomplete export is a zero-file witness. The next discriminator is a retained virtual medium after a stable replay, with observed main-plane JPEG dispatch and a separately verified decoder result. The compressor still needs a captured register-to-DMA-to-completion transition before it can be modeled faithfully.

## Public stock lossless RAF decode

The pin for the CC0 Raw.pixls.us X-T2 sample **865** matched `f756ad5be551a8b3e1b503a8a6f7e8e637fba519c0b0f8c79dd58e94b0287602`, length 23,346,352 bytes. The catalog identifies a lossless compressed 14-bit chart RAF. The public survey identifies stock firmware 1.10. The sample remained in private scratch. [Catalog](https://raw.pixls.us/json/getrepository.php) · [Exact sample](https://raw.pixls.us/getfile.php/865/nice/Fujifilm%20-%20X-T2%20-%2014bit%2014bit%20compressed%20%283%3A2%29.RAF)

The RAF subset inspector identified the single raw strip at file offset 894,464, length 22,451,888. The strip starts with signature `0x4953`, lossless flag 1, format byte 16 and depth 14, matching the upstream header interpretation. The RAF declares a 6048×4038 mosaic. rawpy 0.28.0 with LibRaw 0.22.2 unpacked a full mosaic of that size and a 6032×4028 visible mosaic. The visible range was 1008–10709, with little-endian u16 SHA-256 `78befc05e9cfe6bb16d99528fdd8e4d4b7748b484243d6a01e2c1ba9868b2607`. The public compressed geometry differs from the previously decoded uncompressed emulator controls, which were 6160×4032 full and 6032×4032 visible. A future same-input lossless comparison must register the CFA region and phase explicitly. This result establishes host decoding of a stock X-T2 lossless sample. It supplies neither a same-scene uncompressed twin nor a W14 capture. [LibRaw header parser](https://github.com/LibRaw/LibRaw/blob/09ae0866fbbbec8fe143cee926ebdc6e465da0a9/src/decoders/fuji_compressed.cpp#L1184)

```bash
python -B - "$PUBLIC_RAF" <<'PY'
import hashlib
from pathlib import Path
import sys
import rawpy
from tools.raw_structure import inspect_file, raf

path = Path(sys.argv[1])
info = inspect_file(path)
assert info["sha256"] == "f756ad5be551a8b3e1b503a8a6f7e8e637fba519c0b0f8c79dd58e94b0287602"
data = path.read_bytes()
fuji = raf(data, collect_spans=True)["fuji_ifd"]
(relative_offset, length), = [span for row in fuji["ifds"] for span in row["strip_spans"]]
start = fuji["offset_base"] + relative_offset
assert data[start:start + 5] == bytes((0x49, 0x53, 1, 16, 14))
print(start, length)
with rawpy.imread(str(path)) as raf:
    active = raf.raw_image_visible
    print(raf.raw_image.shape[::-1], active.shape[::-1], int(active.min()), int(active.max()))
    print(hashlib.sha256(active.astype("<u2", copy=False).tobytes()).hexdigest())
PY
```
