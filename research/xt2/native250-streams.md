# Native250 f31 offline comparison

## f39 linked noise-reduction publication

`packing()` now validates and binds the reviewed hook records at
`0xc51cbc` in scratch memory. The stock paired caller at `0x1679748`
enters the compiled NR thunk, reaches its handler and resumes the stock
writer at `0xc51cc4`. The test checks the full prepared block at the
writer entry, then all 36 published address/value pairs. It no longer
calls the provider on a separate stack between the two stock routines.
Both f39 roles and both f35 reference roles passed the three eight-frame
sequences. The receiver still substitutes the register backend.

A separate initialized f39 UI-task test decoded a synthetic Astia recipe
with numeric NR −2. It ran once with a `luma_off` choice and once with
only the numeric field in each role. The linked selector set stock key
0 and extra key 11 for the luma request. The numeric-only control selected
stock key 2 with the extension disabled. The same emulator session used
the linked hook and stock caller without reseeding the provider state.
All four runs published 36 words. The 15 strength words were zero with the
extension and retained 100 in the numeric control.

The UI replay supplies the initial Astia slot, invokes selection on the
initialized UI task and supplies stock profile strengths of 40 or 100
for the verified row keys. It does not trace the stock producer that
selects the strength profile during exposure. The writer proof does not
establish that the NR block is luminance-only or that zero has the
intended photographic effect. Trace the stock profile inputs to
`0x1571c1c` next and retain matched JPEG checks for actual rendering.

Run `packing(checked(STOCK_ELF, STOCK), F39_ROLE / "linked.elf")` with
the f39 role pins.
For the UI test use the private native94 environment.
Run `~/native250-matrix-dj/nr-link.s9dp/reset.py` and `preserve.py`
from native94/test with both `luma` and `numeric`. Script SHA-256 values
`bb427570d61d115fb89f93aaeb36226df745e5698c23e6258a330793a6254647` and
`560799182b1665c9fcbb66281a721b5505ca1d5f17e6e83b43ff383105742729`.

### Exposure-time stock profiles and f39 replay

Stock host exposures produced 160, 100 and 40 in all 15 strength words
for NR 0, −2 and −4 respectively. The Q-menu trace reached property
`0x1d1` with final keys 2 and 0 for the latter two cases. Each still trace
linked the stock profile pack at `0x157219c` with the still frame at
`0x1565b80`. The writer at `0xc51cbc` took `0x1ac8124` once per capture.
The 32 bytes observed at that entry matched the stopped 144-byte block.

`python -B -m tools.xt2_dj.nr_capture TRACE BLOCK --profile-output NEW_BIN`
extracts the three 24-byte input groups from the matched frame and
reports the hashes and strength words. The private run directory is
`~/native250-matrix-dj/nr-stock.kpwn`. The ARM32 observer SHA-256 is
`0baf6e12e0c46ead57f8ea67e314eb7bddb8684aed09ae88cd7bb84427fb2eda`.
Each variant restored the 7.5-second stock snapshot, pressed Q and Down,
applied zero, two or four rear detents, and pressed MENU/OK. Separate
snapshots delivered shutter half for 0.6 seconds and full for 0.4 seconds.
The full-press run observed
`0x1565c20,0x1571c1c,0x1571f84,0x1572058,0x157219c,0x1565b80,0xc51cbc,0xc51cf4`
and dumped `0x1ac8124:144`.

The f39 UI replay passed in both roles using the captured −4 input for
`luma_off` and the captured −2 input for the numeric control. The linked
provider replaced all 15 observed stock 40s with zeros and retained all
15 stock 100s in the control. The other 21 words matched their values at
writer entry in all four combinations. The f39 test invokes selection in
a UI fixture and models the register backend. Effects on detail, chroma
and luminance in JPEG output remain open.

From the same native94 working directory, run
`~/native250-matrix-dj/nr-link.s9dp/reset-capture.py` and
`preserve-capture.py`. Supply `luma` with the absolute path to
`nr-stock.kpwn/run4/profile-input.bin` or `numeric` with the absolute
path to `nr-stock.kpwn/run2/profile-input.bin`. Script SHA-256 values
`79b68eed152cc187077fdefab20b1cd791bd072d39573f7e39daa128007d48f0` and
`fe27ed6b57ebb6c81c3f52f3d2e6beadffb8ee5fce3afaf5190831bd02583f4b`.

### High-ISO isolation and XPP tail layout

A matched stock ISO 6400 pair changed only the 15 strength words when
switching from NR −2 to −4. The host's recorded color, development and
still-tone register states at `0xfff47000`, `0xfff98000` and
`0xfffac000` matched. The NR staging buffer matched its published
registers in both captures. Relative to the earlier low-ISO controls,
ISO 1600 and 6400 changed NR offsets `0x08, 0x0c, 0x18, 0x1c, 0x20,
0x24`. This makes it possible to check that the extension preserves
real ISO-dependent data as well as constant words.

Both pinned f39 applications replayed this pair through the linked
entry and stock writer. Key 11 used the −4 block and replaced exactly
the 15 strengths with zero. The numeric −2 control preserved its
whole block. Both paths published the expected 36 register values.
The backend supplied register-write acknowledgement. The host's
development model never applies the XPP NR unit to the raster, so
the result establishes register isolation for this pair. It gives
no photographic result about chroma processing inside the unit.

Both linked roles of the bank still-effects ZIP
also passed the matched stock ISO 6400 replay. The final publication
zeroed the 15 strength words for NR OFF and retained the other 21.
The numeric control retained all 36 captured stock words. The check
uses the pinned snapshots and modeled register acknowledgement.

The stock X-T2 packer wrote alternating signed 11-bit and 10-bit fields
at `0xfffab07c` through `0xfffab08e`. Forty impulse cases verified
input offsets, sign encoding, saturation and retained bits. In
particular, register `0xfffab084` contains two signed fields rather
than the XP4 builder's four-byte chroma field. The XP4 Color NR LOW
write therefore cannot be ported to that address on X-T2.

Private captures are in `~/native250-matrix-dj/nr-iso-tail.SszN`. From
the previous `run2/clean-menu.snap` and `run4/clean-menu.snap`, hold
`I6400` at 50 ms, then save after 0.55 guest seconds. Reuse the stock
half and full actions for 0.6 and 0.4 seconds. Observe
`0x1571c1c,0x157219c,0x1565b80,0xc514e4,0xc51cbc,0xc51cf4` and dump
`0x1ac8124:144;0x119f2ca:1`. The 1600 control substitutes `I1600`.
Use `python -B -m tools.xt2_dj.nr_capture --matched NR2_DIR NR4_DIR`
with the `out` directories. The receipt rejected a one-bit change
to the captured color register at `0xfff47504`. Pass the two
144-byte dumps in the same order as one entry of
`packing(stock, linked, captured_nr_pairs=[(minus_two, minus_four)])`.
The ISO 6400 block hashes are
`0f7a19aa9d5e939b39d6b1e77d1110a15e9d739dd758d617cdc57ea723e58a9a`
and `af976bb4a0252d307744ff90ce2e20553e2ad6052f58ae87796a9bb704a31692`.

## f35 paired stock calls and broader recipe model

Run the packing command below on both roles. The direct stock caller at 0x1679748 passes the same R4 frame to 0x1565b80 and 0x1565c0c in succession, stopping at 0x1679758. Bit 0 of the leading halfword gates both NR branches. Stock refreshes 0x1ac8124 from the profile at frame +2 before dispatching the writer on this path. The fixture supplies the frame, stock setting, application state and backend acknowledgement. It bridges the linked extension manually at the writer boundary with a separate stack and restores CPU context. No loader or real hardware participation.

Three sequences per role with initial byte fills 00, 5a and ff each passed eight consecutive frames. OFF, skip, stock −4, LOW, OFF, stock 0, OFF, stock −4. The skip neither repacked nor published. All seven active frames per sequence issued all 36 expected address/value pairs. The host never reseeds the unit within one sequence. With initial zero, the expected strengths were 0, skip, 40, 10, 0, 160, 0, 40. The earlier forced reuse result does not reproduce in this sequence. With nonzero fills, each strength word retained the initial bits masked by 0xfc00f800. The extension correctly declined unmatched words. Real initial bits and real chroma and detail effects are unknown. Do not loosen the full-word check.

The same f35 archive provides a second check from the f35 output parent.

```sh
python -B - <<'PY'
import io, os, zipfile
from pathlib import Path
from tools.xt2_dj.verify import STOCK, checked, test_app
archive=Path("f35/reset/offline/XT2-441-DJ-f35-OFFLINE.zip")
with zipfile.ZipFile(io.BytesIO(checked(archive,"e97a2ba5bb92f6e7f1da969ed509eff0b5dd0961759f621b7238d980e21b7a01"))) as z:
    rows={Path(n).stem:z.read(n) for n in sorted(z.namelist()) if n.endswith(".JSN")}
assert len(rows)==54
for role in ("reset","preserve"):
    test_app(role,Path("f35")/role/"linked.elf",checked(Path(os.environ["STOCK_ELF"]),STOCK),rows,current=True)
PY
```

Both roles matched all 2,756 supported modeled orders at two starting states. The 12 additional request fields are film key, DR, numeric NR, two tone axes, Color, Sharpness, extension request, WB mode, Kelvin and two shifts. The original five are both grain fields, both chrome fields and Clarity. Film keys are regression pins. Hidden monochrome Color remains unchanged. No assertion covers the inactive temperature bank. Among the 2,756, 206 require REC menu ownership for at least one row. The other 106 of 2,862 involve Custom 1 and remain unsupported. The separate explicit Auto copy model does not count toward those original orders. This compares document values with compositions of linked pre-receipt requests. It does not execute consecutive menu selections or prove photographic output.

## f35 publication follow-up

With the pinned 4.41 ELF, run the packing portion independently in the same Python environment from the f35 output parent.

```sh
python -B - <<'PY'
from tools.xt2_dj.stream_check import LINKED, STOCK, checked, packing
from pathlib import Path
import os
for role in ('reset','preserve'):
    elf = Path('f35') / role / 'linked.elf'
    checked(elf, LINKED[role])
    packing(checked(Path(os.environ['STOCK_ELF']),STOCK), elf)
PY
```

Both roles passed 45 input states each. After direct linked NR extension invocation, stock 0xc51cf4 supplied all 36 ordered addresses and values from 0xfffab000 through 0xfffab08c to the substituted backend at 0x5ab4c, returning success. Disabling key 11 and reusing the changed block kept all fifteen strengths at zero. Refilling the block before the disabled invocation restored 40. Both conditional outcomes passed in both roles. This establishes a dependency on fresh data if the buffer is reused. It does not establish reuse during shooting, physical register effects, or luminance isolation. No change to the provider follows without evidence of actual call order. Existing replacement, WB, save and provider checks in packing also passed.

Private #763 candidate on the f28 line. No physical acceptance. Control, private build identity and compiler are as in f28 provenance. The stock identity is the 4.41 DAT SHA-256 dd02ec5a862cf0e6f03a519a600ed99435efa442848249945b13ca6d78fabb25.

## Inventory

Compare [OCF unpacked](https://github.com/ocf-archive/fujifilm-x-t2-firmware-tools/tree/55d9bc88f8dd604fd28a839d155aacb13b4cf776/unpacked) and [decompiled](https://github.com/ocf-archive/fujifilm-x-t2-firmware-tools/tree/55d9bc88f8dd604fd28a839d155aacb13b4cf776/decompiled) at the same revision. Use bytes over conflicting product, version and function count labels. No code imported. Both streams match all 11,752,284 bytes of the stock ELF slices. All 699 target absolute names match both linked roles, 496 are in those streams and 186 coincide with indexed starts. Addresses alone do not establish semantics.

Use [build and replay commands](native250-startup.md) with fresh output f31, then for each role use Python 3.12, pyelftools and Unicorn 2.1.4.

```sh
XT2_INVENTORY="$SCRATCH/$ROLE.tsv" python -B -m tools.xt2_dj.stream_check "$OCF" "$STOCK_ELF" "$SRC/decomp/mods/targets/xt2-441.json" "$OUTPUT/$ROLE/linked.elf"
python -B -m unittest discover -s tests -p 'test_xt2_dj*.py'
```

Both inventories produced dd7b6b7212b99d5f1cc187337b4a859ad3a2795d6a459b896b18a4628bdbddf5. Of 25,961 indexed entries, 25,955 have apparently complete exports, three failed, one ends mid-function and two lack bodies. Stream 1 claims 25,291 functions but its index cuts off after 15,419. Another 309 addresses have labels only and 9,420 potential ARM branch targets are unclassified. Aligned words in tables can resemble branches. Indirect calls, tail calls and other instructions can be missed. No exhaustive function identification claim.

## Static leads and isolated execution

- Stream 0 0xc214bc has conditional replacements in modes 0x1d, 0x1f and 0x20. WB 0x1cf and DR 0x208 can become 0. NR 0x1d1 and 0x213 through 0x216 can become 4. Trace flag 0x12193b6 and WB compensation 0x217 before attributing a grey menu to these rules. 1,792 isolated cases passed per role.
- Stream 1 0x1543344 saves ten values, updates individual entries and restores them, then 0x15432c8 reapplies settings. Synthetic ARM save/update/restore passed. Next resolve dispatch at 0x154b794 inside 0x154b700 and observe saved highlight 0x1ab2900 and shadow 0x1ab2884 during actual dial input. Check 0x15089d0, 0x1508aa0, 0x1533c08 and 0x1504ed4 for selection versus numerical changes.
- Stream 0 0xbff55c writes paired bytes at 0x119f2b4 plus twice slot plus axis. 24 isolated WB checks passed. Do not equate slots with bank identities. Trace 0xbfae88, 0xbfaf28, 0xc21964, 0xc21a44, 0xc26cc0 and 0xc26ef0 through live fallback 0xb538d8 and 0xb538e8. No measured WB write authorized.
- DR candidates include 0xc21de0 mode 0x20 with 0x119f78b values 2, 5 or 12 and DR 2 or 3, table 0xeefa0c via 0xc26698 and 0xc26228, and stream 1 validator 0x1506484. Trace recursive eligibility 0x15579ec with 0xc20c3c, 0xbf6090 and 0xbf628c under matched regular and Q inputs. Check initialization 0xc25890, conversion 0xc1befc, film/DR/shadow families 0xc0a40c through 0xc0a97c, binding 0x15646a0 and automatic factors 0xb8fc64. These leads do not establish user error or justify ignoring dependencies.
- NR profile setup 0x1565c20 calls 0x1571c1c and 0x15719a4. Distinguish adjacent 0x15721a8. Follow 0x1565b80 via 0x15c5148 and 0xc51cd8 into 0xc514e4, then 0x1565c0c via 0x15c52d8 and 0xc51cf4 to 0xc51cbc. For three groups and five entries, offset 24*g+4*j adds to input +6, profile +0x2a and low output +0x30. Adjacent input +4 feeds high output +0x32. Packing impulses and 45 linked NR cases passed per role with synthetic state. The extension changes entire matching words, so this does not prove luminance isolation.

## Integration and holds

21 originals request luma_off with numeric -2. Use enrolled minus_6 key 11 after provider checks and readback. Key 10 is LOW. The provider uses a -4 base which may affect other processing. Numeric fallback metadata survives until an intentional edit. Provider refusal, selection and clearing passed with modeled notification. Effective chroma, detail and NR remain open.

Both roles passed graphics caller, startup meter, extended detail, detached Auto editing, name validation and cancellation with substituted keyboard, simulated append and failure tests. Independent f28 review reproduced a late competing file overwrite in a mock. Mode 1 lacks demonstrated exclusion. f31 returns false at admission and before write. Only modeled single-writer tests substitute availability. Physical saving, replacement, restoration and deletion remain unavailable. Verify exclusive creation, source revisions and delayed completion before changing the gate.

11 host tests passed. Each role redecoded 54 copies, retained 21 requests, checked 53 pre-receipt rows and refused one original Custom 1. Five-field models cover 2,756 ordered pairs plus 106 unsupported originals modeled separately with explicit Auto substitution. These are not camera results. Check combined film and nonempty tint through the real catalog. Reset packaging verified all regions and 56 entries, zero stack failures, 245 review entries, accepted false. No stock boot, first-visible-frame, or photographic claim.

## Owner plan after review and separate authorization

Keep Native250 until release. First time startup to visible display and ready indication with COPY and OFF. D compare explicit zero, omission and manual edits across pages. E hold exposure, focus and lighting for Clarity 0, -5, 0, +5 and matched NR -2, -4 and extension shots. Compare fine colored edges and neutral texture. Record regular and Q availability while changing one of aspect, ISO, DR priority, AF area, drive, simulation or recording format. F log both dials and all directions for each tone axis, half steps, reopen and restart. G check protected banks and custom WB before and after. Defer persistent library tests until exclusive storage qualifies. H compare dimensions, aspect and RAW pairs. I compare monochrome tint, cross-generation settings and unsupported rows. J repeat changed paths, verify AUTO3 and exposure preferences, compare menu and file evidence. Preserve prior shutdown results.
