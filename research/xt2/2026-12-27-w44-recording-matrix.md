# W44 X-T2 4.41 still recording matrix

Offline, nondeployable. This work compares matched strict native still
captures on stock 4.41 and the W38/W40 sealed boot pair. Outcomes are
recorded separately for native capture, card verification and host decode.

## Matrix definition

Use single drive with the same readout scene, settled input, one shutter
sequence and a clean virtual card for each cell. For every geometry apply
each row below. Choose the geometry before switching to RAW-only when
that choice greys the size picker. Treat that as a request and verify the
actual RAW and its preview independently from the JPEG geometry.

| Quality | Files requested | RAW recording settings | Stock 4.41 |
| --- | --- | --- | --- |
| Fine | JPEG | Inapplicable | Available |
| Normal | JPEG | Inapplicable | Available |
| Fine+RAW | JPEG and RAF | Uncompressed, lossless compressed | Available |
| Normal+RAW | JPEG and RAF | Uncompressed, lossless compressed | Available |
| RAW | RAF | Uncompressed, lossless compressed | Available |
| Ultra Fine | JPEG | Inapplicable | Unavailable |
| Ultra Fine+RAW | JPEG and RAF | Uncompressed, lossless compressed | Unavailable |

| Stock aspect | L | M | S |
| --- | --- | --- | --- |
| 3:2 | 6000×4000 | 4240×2832 | 3008×2000 |
| 16:9 | 6000×3376 | 4240×2384 | 3008×1688 |
| 1:1 | 4000×4000 | 2832×2832 | 2000×2000 |

These are the stock menu dimensions from the
[X-T2 manual](https://fujifilm-dsc.com/en/manual/x-t2/menu_shooting/image_quality_setting/index.html).
The stock matrix has 72 requests. The candidate's split I.Q. Image Size
picker selects L/M/S, while Shape & Aspect controls the aspect separately.
Add the candidate's six default extended aspects (17:6, 65:24, 2.35:1,
4:3, 5:4 and 7:6) to each size. Together with the three stock
aspects, this yields 27 geometries and 297 candidate requests before
availability checks. Treat the optional 2.39:1 and 1.85:1 presets and any
editable custom ratios as additional configured cases. The crop catalog
defines a separate 21:9 variant. W44 has no evidence of its availability
in this sealed X-T2 build. The preset inventory is static evidence from
the W38 SDK at `2c803fdb7bd850a384ffd9a3277bc167ae69a5a4`,
`decomp/mods/lib/capture-crop/include/fm_aspect_presets.h`, SHA-256
`57d618d1fd8001eccdf4f188579f90cd1d4ed19935cbfde0233174211a4e967b`.
M24/M25 record prior menu evidence.

Stock Fine and Fine+RAW are the comparison controls for the corresponding
Ultra Fine modes. Compare count, dimensions, pair stem, RAF structure and
decoded CFA. For JPEG size class compare output sizes and quantization on
the same scene. Ultra Fine is expected to change JPEG quantization, with
stock retries still eligible. Candidate-only aspects require a checked
crop and stock-sized RAF, with a stock 3:2 capture as the source-geometry
control. Apply the same tests before and after a confirmed recipe before
claiming recipe preservation.

## Input identities and evidence limits

| Input | SHA-256 |
| --- | --- |
| Stock 4.41 DAT | `dd02ec5a862cf0e6f03a519a600ed99435efa442848249945b13ca6d78fabb25` |
| Pinned application startup map | `ad482f68bfbc164040926b1d3c033c4765744e9455d55754ba3fe765035282c1` |
| Regenerated decoded-image receipt | `ea0595479c2ec49de6d299b39e00b80e1cb52e6f63886964ee7c27d948882a90` |
| W38 unseeded ZIP, reported provenance | `6a93d64e2a8bd74c560a2182caf1e7947214f31eff621ccbbf1d44c4fe7bef3e` |
| W40 exercised ZIP | `dca8efd20c601394cc7b30f982d9ddfe09c9f8a862dd8d8ad55c75b04df7a1bb` |
| Shared W38/W40 FFBOOT.BIN | `cf7990570c1fa87d55a48ea27b04afeb14ea41b88ee7dfef9008662818d463f5` |
| Shared W38/W40 FFSYS.BIN | `b1e52216d083b43b430b2abcb880ebf72ca055c0ff9623d23bc03bddcb539351` |
| Strict host native extension | `292cf28f031fc808c33d71fbd065826e176dd6d9a5081842b80995df336bc071` |
| W37 x15 scene BMP | `1734459f93f389f214cefeb7acab8b5ef750d2c359f34ded62954fe6ec00b4b3` |
| Starting virtual FAT snapshot in both arms | `cfe3ddcf74eb98e4587c8ed8ae04bc135951bea53df4f87c16e8863de5188947` |

The W40 driver holds the
W38/W40 boot pair fixed. W44 exercises the W40 seed variant. The matched
stock control uses the ordinary ROM route with the SD boot keys released.
Both cores reached the stock application entry. Only the candidate took
the overlay load path and matched the executable FFBOOT sample and
Compositor word. Both arms used identical package-bearing starting FAT
bytes, settings profile and scene stimulus. The stock route left the
candidate boot members unused.

The native CPU executes the firmware's capture, encode requests, file
allocation and save code. The virtual board supplies scene pixels,
sensor and mechanical input timing, lens and shutter models, JPEG
encoding, DMA/interrupts and the sparse SD controller. Exact execution
with quantum 100 and refusal continuation disabled stops on unsupported
MMIO. The replay does not supply a PC-triggered compressor acknowledgement.
File sizes and pixels are evidence for the modeled scene and encoder.
Physical media timing, silicon output, stock-loader acceptance and
photographic equivalence remain unverified.

The static comparison reused `tools.xt2_dj.recording_windows.compare`
with its expected archive pin set to the W40 hash. All nine stock
decoded images matched. Five stock compressor windows matched W40
FFBOOT, and words at `0x015b2244`, `0x016bbba0` and `0x02a232e8`
differed as in [W19](native250-p1-recording.md). Static receipt SHA-256
`8b3740f18ddfb426db84d8f8e15e3b89bed216f1b11041ff9182ff5e15f3fc4a`.
This does not exercise descriptor consumption or compressor completion.

## Visible geometry defect

Matched M 3:2 Fine runs produced one complete JPEG per arm. Stock
saved 4240×2832 (609,313 bytes) and W40 saved 4240×2824 (607,794 bytes).
The candidate's I.Q. frame showed M 3:2 and Fine before the shot. The
eight-row loss is a native offline recording regression. Both JPEGs
decoded, had SOI and terminal EOI, and used the same Fine quantization
sums. The virtual media was stable and passed read-only FAT checks.
The candidate JPEG's EXIF PixelXDimension and PixelYDimension also
reported 4240×2824. An independent Q Image Size selection on a
restored W40 checkpoint reproduced the same saved dimensions and
607,794-byte size.

`FM_XppStill_sourceCrop` at `0x02f4f9cc` and the JPEG encoder callback
both route stock-sized inputs through the common `main_crop` gate in
`decomp/mods/aspect-ratio/xpp/capture.c` (W38 SDK source SHA-256
`cc545e14e7dfbaf78b01784b51f118c0e011461c348747c553aee025bb22150b`).
The gate accepts default 3:2 on a stock 4240×2832 input. The linked
generic geometry rounds down to 2824 and centers the window four rows
from the top. The isolated crop probe
supplies only the selected aspect getter and runs the actual W38 crop
routine. On 3:2 it returned no crop for L and S and returned
`(left=0, top=4, width=4240, height=2824)` for M. Its 16:9 branch
returned 6000×3376, 4240×2384 and 3008×1696 for L/M/S. The S 16:9
linked geometry differs from the advertised stock 3008×1688 in this
forced-input probe. The sealed W40 S 16:9 Fine capture through Q
actually saved 3008×1688 and matched stock. The forced-input geometry
therefore carries no S 16:9 recording defect verdict.
The probe used the W38 ELF SHA-256
`ac96b82e1c7eec7686ce8bdb11c7e54f8e2ac579c6342d54340c2d42c3187c41`
and produced stdout SHA-256
`a7fd72c11d7a525a72acddeab731beaa1a2194e60365d86852e92bcdb1f47d5c`.

Make the extension crop branch default off for native aspect rows
and pass their selected aspect to the stock size
and dimension path. Admit extension crop only when the effective preset
explicitly requests an added aspect and the existing recording-mode
gate allows it. Apply that decision to the developed-plane crop and the
encoder callback, so the JPEG and metadata use one geometry. Validate
all nine native dimensions and the existing added-aspect path before
enabling the fix in a sealed package. No firmware patch was built in W44.

## Lossless RAW boundary

Stock L 16:9 Fine+RAW saved the uncompressed pair. After its Raw
Recording picker selected Lossless Compressed, the subsequent full
press stopped on CPU0 at PC `0x0005ab54` on a 32-bit write of
`0x00fc0507` to `0xfffca008`. This reproduces the W6 boundary on the
W44 strict host. The first write configures the unowned compressor
block. Descriptor-driven input DMA, the lossless byte stream, terminal
result/status registers and completion IRQ all remain unmodeled.
No compressed file can be credited from that run. The last complete
card was the preceding uncompressed snapshot. The stock RAW-only
control decoded the same visible 6032×4032 mosaic as both L 3:2 and
L 16:9 Fine+RAW controls.

The sealed W40 I.Q. row displayed Raw Recording as Uncompressed.
MENU, RIGHT and dial attempts left the row unchanged even after Q
committed RAW+Fine. W44 did not establish candidate lossless
selection through that route. A separate stock check showed the
lossless menu choice but found no settled NOR change after leaving
the menu and advancing another 1.2 billion instructions. This left
no stock-generated cold profile to use as a candidate input.
The modeled board has no validated X-T2 power-off input, so this
experiment did not exercise a shutdown save. The sealed candidate
lossless capture remains unrun.
The corrected stock profile attempt produced stdout SHA-256
`f0baf98563f6da3a5938d34e8583b763cbac373931636707cfb6088ee174aee3`
and stderr SHA-256
`c2ed7839b0e5416c0d5a5ea091e855cdfda8725c4104d1fb3210e7afba74d7ae`.

## Candidate recorded pair

The sealed W40 guest entered Q from REC, moved to Image Quality and used
six forward rear detents from Fine to RAW UF. The provider reported
`enabled=1`, key 7, one Ultra Fine encode and five traced requests.
MENU/OK closed Q. A real modeled S1/S2 press and release recorded
`DSCF0001.JPG` and `DSCF0001.RAF` at L 3:2 with Uncompressed RAW.
The SD revision was 3508, busy was false and fault histories were empty
at both post-release observations. The saved virtual settings document
reported `ultra_fine_raw`. The clean card contained neither capture
file before the shot.

The saved JPEG is 6000×4000, 1,148,106 bytes, and decodes completely
with SOI/EOI and 4:2:2 sampling. Both quantization sums are 64,
compared with 100/115 and 1,148,074 bytes in the stock Fine+RAW
control. The 49,875,456-byte RAF has one bounded 49,674,240-byte
uncompressed strip at offset 201216. It decoded at 6160×4032 full
and 6032×4032 visible. The visible CFA digest is
`2eeb9335fa88d63668c281f5adfbaedd01baf98c8340f120aa1f0c980adebf34`,
identical to the stock Fine+RAW and RAW-only controls. The virtual
FAT check exited 0. A second clean checkpoint used Q's Image Size
tile to select L 16:9, then repeated RAW UF with the same provider
readback. The 6000×3376 JPEG was 979,863 bytes with the same 64/64
quantization sums. Stock Fine+RAW at that size saved a 979,832-byte
JPEG. The L 16:9 RAF matched the uncompressed stock strip structure,
byte count and visible CFA digest. Both modeled pair cases use a
neutral, unchanged recipe state. Physical recording acceptance is unrun.

## Candidate Ultra Fine JPEG-only

At L 3:2, five Q rear detents from Fine selected UF. The sealed guest
reported provider words `[1, 6, 1, 3]` after recording and saved the
quality choice `ultra_fine`. The virtual card contained one JPEG
and no RAF, with 6000×4000 dimensions, 1,148,106 bytes, SOI/EOI and
64/64 quantization sums. The FAT check exited 0. Cold recall and
primary overflow/stock retry remain open for this exact candidate.

## Recorded cells and remaining scope

Capture receipts list the files in
each inspected settled virtual snapshot, exact sizes and digests, and
decoded pixel or visible CFA digests. JPEG sampling code 1 is 4:2:2.
RAF dimensions in the width and height columns are the decoded full
mosaic. All listed media had an empty SD fault history and passed
read-only FAT validation. Repeated state samples check that the medium
was idle and the revision stable. They are observations of one shutter
event per snapshot.

| Arm | Strict complete capture cases |
| --- | --- |
| Stock | Fine JPEG at all nine native size/aspect settings |
| Stock | Fine+RAW Uncompressed at all nine native size/aspect settings |
| Stock | Normal JPEG, Normal+RAW Uncompressed and RAW-only Uncompressed at L 3:2 |
| W40 | Fine JPEG at all nine native size/aspect settings, with a dimension regression at M 3:2 |
| W40 | Fine+RAW Uncompressed at L 3:2 and L 16:9 |
| W40 | Ultra Fine+RAW Uncompressed at L 3:2 and L 16:9 |
| W40 | Ultra Fine JPEG, Normal JPEG, Normal+RAW Uncompressed and RAW-only Uncompressed at L 3:2 |

The Fine+RAW comparisons matched stock JPEG dimensions, byte counts,
quantization and decoded JPEG pixels at L 3:2 and L 16:9. Their RAF
strip layout, byte counts and visible CFA digests matched stock. The
full container hashes may differ with guest metadata. Eight of the
nine W40 Fine JPEG geometries matched stock dimensions, byte counts,
quantization sums and decoded RGB digests. M 3:2 was the only
mismatch in that sweep. W40 Normal JPEG, Normal+RAW Uncompressed and
RAW-only Uncompressed at L 3:2 also matched their stock controls on
those applicable fields and the RAF visible mosaic.

The first stock
Normal+RAW attempt reused the RAW-only card and hit the host's
165,000-sector sparse allocation bound. The fresh checkpoint repeat
completed both the Normal+RAW and Normal JPEG cells at L 3:2.

The stock matrix has 21 completed cells, one compressor stop and 50
unrun cells. W40 has 17 recorded cells, including the M 3:2
dimension regression, and 280 unrun cells in the default domain.
Repeated controls and failed routes do not add cells to these counts.
The matrix covers selection domains so
future replays can distinguish unrun settings from modes that stock
does not expose. Recipe-before/after, retry, media fault injection and
physical cells remain separate acceptance work.

## Public upstream

- [openfugaku/openfugaku-tools #1749](https://github.com/openfugaku/openfugaku-tools/pull/1749),
  head `1b905addce0f88102b405bd65794d708ec60a284), reports XPP movie
  playback, decoder events, timed audio and 48 MHz timing. Its X-T2
  still capture/playback row was unrun. Timed completion is a useful
  model constraint for a future compressor.
- [openfugaku/openfugaku-tools #1816](https://github.com/openfugaku/openfugaku-tools/pull/1816),
  head `c040693146661ad0dabb19cd488a55bdfdb1793e`, reports a stock-owned
  MOV finalized from modeled H.264 access units and interrupts. It
  independently checks decoded tracks, sample tables and a restart
  control on X-T20. That pattern motivates separate capture, container,
  decode and repeat checks for stills. The movie codec at `0xfffcc000`
  supplies no lossless still RAW job semantics for `0xfffca000`.
- [JPEG limits commit](https://github.com/openfugaku/openfugaku-tools/commit/8a9895b2671115750c6eff84de3c87d4ef42a07d)
  raises codec limits for medium-format frames and models the XP4
  destination-high register. Stock X-T2 geometry fits even the prior
  side and pixel dimensions. XPP output allocation and retry limits
  remain separate from the upstream host codec maxima.
- [Bayer readout commit](https://github.com/openfugaku/openfugaku-tools/commit/e3a23b510604db93f0aabebd029dbd6d8516b059)
  carries the declared CFA through readout, statistics and development.
  Use the X-T2 X-Trans phase and full/visible mosaic registration for
  same-scene comparisons.

No upstream code imported.

## Reproduction

Use WSL Ubuntu 24.04 with the pinned W40 cold replay, CPython 3.14.8
and the private W37 scene. The W40 source driver hash is
`0b382262318bc54bae8dc5316937593fe01b4de9c4074655b63b56887a206042`
and its launcher hash is
`d80dbd7be3b3ebf5ef52544a68e0dc3a88fb888b01b656c845ec0fbfba982545`.
The input files and observations-only driver changes are in
w44-replay-inputs. Keep the W40 archive, extracted
archive inventory, boot assets and scene read-only. In private scratch,
link W40's `virtual-direct.zip`, `card-files`, `required-offsets.json`
and `w9.sparse`, plus W37's `scene.bmp`. The launcher rejects a new
run below 1 GiB of available WSL memory.

```bash
inputs="$repo/research/xt2/w44-replay-inputs"
patch -o run.py "$w40/run.py" < "$inputs/w40-replay.diff"
patch -o launch.sh "$w40/candidate.sh" < "$inputs/launcher.diff"
sed 's/until(board.instructions+55_000_000)/until(board.instructions+160_000_000)/' \
  run.py > slow.py
python3 "$inputs/batch-gen.py"
export RAYON_NUM_THREADS=2 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
RUN_SCRIPT=run.py bash launch.sh w44-stock stock-b < "$inputs/inputs.txt"
RUN_SCRIPT=run.py bash launch.sh save candidate-b < "$inputs/inputs.txt"
RUN_SCRIPT=run.py bash launch.sh w44-stock stock-wide < "$inputs/wide.txt"
RUN_SCRIPT=slow.py bash launch.sh save candidate-wide < "$inputs/wide.txt"
RUN_SCRIPT=slow.py bash launch.sh w44-stock stock-quality < "$inputs/quality.txt"
RUN_SCRIPT=batch.py bash launch.sh w44-stock stock-geometry < geometry.txt
RUN_SCRIPT=batch.py bash launch.sh w44-stock stock-normal < "$inputs/normal.txt"
patch -o ultra.py slow.py < "$inputs/ultra.diff"
RUN_SCRIPT=ultra.py bash launch.sh save candidate-ultra < "$inputs/ultra.txt"
patch -o interactive.py slow.py < "$inputs/interactive.diff"
RUN_SCRIPT=interactive.py bash launch.sh save candidate-correct < "$inputs/candidate.txt"
python3 "$inputs/candidate-extra-gen.py"
RUN_SCRIPT=interactive.py bash launch.sh save candidate-extra < candidate-extra.txt
python3 "$inputs/stock-pairs-gen.py"
RUN_SCRIPT=batch.py bash launch.sh w44-stock stock-pairs-extra < stock-pairs-extra.txt
patch -o profile.py slow.py < "$inputs/profile.diff"
RUN_SCRIPT=profile.py bash launch.sh w44-stock stock-profile-r2 < "$inputs/profile.txt"
```

`stock-geometry` restores an in-memory checkpoint after REC before
each case and verifies the starting card digest. `slow.py` gives menu
animations additional guest instructions. `candidate-wide` was a route
discovery attempt. Its stock control navigated the stock combined
geometry picker, while the same input on W40 chose M 3:2 and did not
select the requested RAW+Fine or Lossless Compressed modes. Its later
export guard also refused changed settings after a menu edit. The
first M 3:2 JPEG was exported before that guard failure. Similarly the
first alternate Ultra Fine pilot left provider enabled/key/encode/trace
words zero and its JPEG cannot be credited as Ultra Fine.

The scratch launcher uses `bubblewrap` 0.9.0-1ubuntu0.3, with
an isolated virtual card and no network. Inspection uses mtools
4.0.43-1build1, dosfstools 4.2-1.1build1, Pillow 12.2.0, rawpy 0.28.0
and LibRaw 0.22.2. Ubuntu package hashes are
`2461f1beee9cb04c8942739fe1a2b37e7b7c2a3d518f0779dc75f9245baa3094`
(bubblewrap), `deb50411c17b001c2400dd8a0146f39d12070a2fe5e92d734b1c6d0e73119262`
(mtools) and `ace1ecc42b4d842f8e7a931933824a626dcdb7d4916470833f330ccad82afd63`
(dosfstools). Unpack into scratch `pkg/`. The inspection script
reconstructs only the virtual card, scans DCIM recursively, decodes
the extracted JPEG/RAF, then runs `fsck.fat -n -v` on a private
partition view. An early checker with buffered input sought across
allocated extents incorrectly. The corrected unbuffered copy and a
direct directory read confirmed DCIM's `.` and `..` entries. The
run retains the virtual FAT formatter's uninitialized FSInfo free
count, which also appears at baseline and is informational.

```bash
cd "$repo"
python -B -m tools.xt2_fw.startup_image_set --startup-map "$map" \
  --update-file "$dat" > "$scratch/image-set.json"
python -B -m tools.xt2_fw.evidence_check --firmware-sha256 \
  dd02ec5a862cf0e6f03a519a600ed99435efa442848249945b13ca6d78fabb25 \
  "$scratch/image-set.json"
PYTHONPATH="$repo" "$decoder_python" -B research/xt2/w44-recording-inspect.py \
  "$snapshot" --mtools "$scratch/pkg/usr/bin" --scratch "$scratch" \
  --fsck "$scratch/pkg/usr/sbin/fsck.fat"
PYTHONPATH="$repo" "$linked_python" -B "$inputs/crop-probe.py" "$w38_elf"
python -B tools/doc_check.py
python -B tools/xt2_dj/function_ledger.py --check
```

The final WSL host suite passed 74 tests and 1,539 subtests with
`python -B -m pytest -q -rs -p no:cacheprovider tests/test_xt2_dj_*.py
tests/test_xt2_evidence_check.py tests/test_xt2_function_ledger.py`.
The run used the resolved Git common directory and W38 test
environment after merging main `dfeb14737b052857c861f89e68276cf1a4da6837`.
The ledger test verifies that the four W44 recording citations resolve
to this note and classify as native emulation with partial coverage.
The generated ledger check and documentation check passed.

| Replay driver | SHA-256 |
| --- | --- |
| `launch.sh` | `0f5fb002f557a975d67f22b30e461846fa7d656bc32b36da5fc773d11570ed27` |
| `run.py` | `c7a024b3ee2a8c3aa2f013c6ff1fa9fa7309582cd68d74110d85074e58797883` |
| `slow.py` | `75c46f5ffe180d51852dd954c510e7f5266dd60336a8942d59490a2e7e44f78e` |
| `batch.py` | `0fb4656fbbbc41ab08696348c588b24ace840d6c50028fd711fee71169d7de6b` |
| `interactive.py` | `0f8331e3293c4dee22d8a3f7814592890ebd2d31cdbaa59cd697fdeb72f2b243` |
| `ultra.py` | `6f019370d76ed08e9e69da1e811c7cddef4b352f25fe5cd97844819a3e4b65b2` |
| `profile.py` | `28a7db3c67569729cae1e946651f77195f3d0b0bb5741840d2a001d223590306` |

| Native arm | Stdout SHA-256 |
| --- | --- |
| stock-b | `687f2a4ca43c872bf8d13bfb4ff220108806638c3dbca164275708575d60636a` |
| stock-wide | `7210f3b5b27a71c9da789d0c3796bd6367c2cc4393e7b14a6975b22f0480eee0` |
| stock-quality | `7cd35a3ef5b823d3bf87905fec9ef820c6034755be121c83ba0455131ab4d2c0` |
| stock-normal | `60fd8c1759a665d88e5a49ac65156c4d8e62c7ea248e0d46f625117c9c6000d1` |
| stock-geometry | `3938ee11000ce9839b6c7c3979b972cc0c801e79828a8ac6829dafd1a76ad780` |
| stock-pairs-extra | `652c0ee69ddf049587cf8acaeace8a746333dd6ada076370c38503754bb513f6` |
| candidate-b | `1b88e6285d447a1213d0845e9b7f6b90b0c2dc30a3b06db42a14b370f0ed0525` |
| candidate-wide | `48d15e3e136b8ac0f948b166de0b4a7488d7268ab178e3535e9da08b794aacac` |
| candidate-ultra | `5f1691449ca17c3a55717e7f30414d8d56d1fd115114a4e5b0c9b33c5d2d` |
| candidate-correct | `d8c9ddf7e3fef5ee73f23e8141ab7d840ce4e535f7258154cbaefa4932f60b46` |
| candidate-extra | `f7cc7af236f9d7c6e21745e9821d0723b828214a85f39e40bf9863c0aade6aab` |

Stock lossless-stop stderr SHA-256
`69b5310df000c8b10fff4f23dc9b14077dbf5b50e622108041e4ed7ca7601633`.
Capture receipts TSV SHA-256
`fd85ca44171b4525ca5af6dda262054ae7627a1ea7f0338caffd84f83bdcbd9c`.
The candidate and stock camera output, virtual card snapshots and
binary assets stayed in private scratch.
