# X-T2 4.41 f35 saved tone restoration

Private upstream 2c803fdb7bd850a384ffd9a3277bc167ae69a5a4, d-range-priority/priority.c saves the prior highlight and shadow keys on entry from OFF. They can remain in storage after returning to OFF. The mapping in tone-curve/xpp/values.c runs from +4 to −2 (keys 0 through 6). Unlike the XT20-211, XE3-132 and X100F-212 targets, targets/xt2-441.h lacked a maximum override. Consequently d-range-priority/storage.c rejected the two negative whole tones at reload. In f34 the decoder returned −22 at shared setting index 19. This is a reproducible failure mechanism. The owner's actual saved section is unknown.

The pinned 445-storage overlay raises this maximum only on the 4.41 target. Against f34 the sole byte change per linked ELF is 04 to 06 at file offset 0xea514 Reset or 0xea37c Preserve. Control unchanged. See [prior build and boot procedure](native250-settings.md) and the private f35 manifest.

```sh
set -e
python -B -m tools.xt2_dj.priority_check "$F34" --f34
python -B -m tools.xt2_dj.priority_check "$OUTPUT"
python -B -m tools.xt2_dj.settings_fixture "$B" "$F34" --f34
python -B -m tools.xt2_dj.settings_fixture "$B" "$OUTPUT"
cd "$NATIVE94/test"
for role in reset preserve; do
  "$PY" -B "$F34/$role/settings_negative.py"
  for case in off weak invalidCL invalidDR invalidKey negative; do
    "$PY" -B "$OUTPUT/$role/settings_$case.py"
  done
done
```

Use fresh role directories with the corresponding linked applications and private fixture inputs. Unicorn 2.1.4 Cortex-A7 with VFP runs linked priority selection, serialization, cleared-state decode and restoration with substituted stock reads and applies and synthetic soft key 4. Four priority states including OFF after WEAK × four prior DR keys × seven highlight × seven shadow keys per role gave 400 accepted and 384 rejected on f34, 784 accepted with matching restoration on f35. Eight invalid boundaries stayed rejected and all eleven Clarity levels round-tripped. These are state combinations, independent of the ordered recipe matrix.

Virtual card boot with +5 Clarity and WEAK retaining DR 1, highlight 5 and shadow 6 reproduced phase 12, failed 1, state 1 and permit 0 through step 55 in both f34 roles. All 15 direct eligibility probes returned zero. Both f35 roles restored [2,1,5,6] at step 32 with permit 26 and state 2. All 11 Clarity and four Priority predicates returned one. Twelve f35 boot cases met expectations, including rejection of missing shadow, key 7 and Clarity 6. Probes ran on a stopped task. Actual menu, Q availability and other disabled controls remain unproven.

Additional f35 regression followed [input checks](native250-dials.md) and [stream checks](native250-streams.md). The 44 input/display cases produced state.json SHA-256 954e024156ffce94f28ea9623407cc1d0bbc9a5acb0346055750c503a97c10c8 and 3d1c351a5728db2012a8ffc9ba0835401f33bdff7b26825514a11805a68bb804 respectively. Storage and range checks passed 194 cases. Receiver, catalog, verification and stream checks passed. WB results are scoped to linked getters and selected rows. The modeled matrix still separates 2,756 transitions from 106 involving Custom 1.

Offline only. Manifest acceptance remains false. After independent review and separate owner clearance, first verify retained negative tones across WEAK, restart and OFF, compare both menus, then repeat fixed-scene Clarity 0/−5/0/+5 and confirm numeric Tone Curve movement, fractional save and recall. Keep the library writer locked pending file identity and exclusion checks. No conclusion about display timing or rendering follows from this correction.

The owner reports that all options appeared grey at ISO 1600. A linked option-predicate replay resolves the Priority menu descriptor, substitutes only its settings-section readiness result, and supplies no stock ISO or exposure getter. In each Reset and Preserve image at f34, f35 and post-f35 MENU_HINT, all four valid options returned false before readiness and true after it. Indices −1 and 4 were rejected in both states. This identifies a single shared gate sufficient to disable even OFF. It does not establish the section state on the owner's camera. Run priority_check with the MENU_HINT build directory and --menu-hint for the post-f35 comparison.

In three fresh stock application-profile runs using the Stage E configured description, hold I1600 at 5200 ms, hold S-1/30, S-1/125 or S-1/1000 at 5500 ms, then use the same menu inputs starting at 7000 ms. At 13 s all three rendered the same frame (SHA-256 6c12d78c4a36b657d632da2d9fd589dcc5f78929cb2e80ea31d17cc72163084e) with DR100 selected and DR200 and DR400 available. The numbers describe modeled dial inputs. The experiment did not exercise automatic ISO or the modified menu's parent-row rules.

## Stock drive, aspect and AUTO3 isolation

The corrected optics host (SHA-256
`7e16d530dbccb3833ab485f1c20d1e9f07b1bd7c89aa570b3fe7e8574c39af58`)
opened the real stock Dynamic Range menu from virtual controls. The
menu's node at `0x11802c0` resolved to table `0xee5ee4`, key
`0xbe`. Four availability bytes at node offset 32 represent Auto,
DR100, DR200 and DR400 respectively. A zero enables the row.

| Stock inputs | ISO selector byte | Drive class | DR availability bytes |
|---|---:|---:|---|
| Manual 1600, Single, 3:2 and 16:9 | 20 | 0 | 0 0 0 0 |
| Manual 1600, CL and CH, 3:2 | 20 | 1 | 0 0 0 0 |
| Manual 1600, CH, 16:9 | 20 | 1 | 0 0 0 0 |
| Manual 1600, Bracket, 3:2 | 20 | 4 | 0 0 0 0 |
| ISO dial A, default AUTO1, Single, 3:2 and 16:9 | 2 | 0 | 0 0 0 0 |
| ISO dial A, selected AUTO3, Single, 16:9 | 4 | 0 | 0 0 0 0 |
| Manual 1600 after selecting AUTO3, Single, 16:9 | 20 | 0 | 0 0 0 0 |
| Manual 200, Single, 16:9 | 11 | 0 | 0 0 2 2 |

The displayed AUTO3 selection corresponded to the stock ISO byte at
`0x119f2ca` changing from 2 to 4 when the dial was on A. In a separate
replay, two Down presses from DR100 and MENU/OK changed the stock DR
byte at `0x119f2cc` from 1 to 3 and closed the choice list. This checks
the selected setting as well as row availability. The AUTO3 bank used
stock profile values. Protection of the owner's exact bank values has
separate linked evidence.
CL and CH share the category byte at `0x119f260` in this check. The ADV
run stopped at an unmodeled write to `0xfffd2000` before the menu.

Reproduce with the action JSONs and stock host runs in
`~/native250-matrix-dj/stock-dr-drive.wnt2`. Use the stock recording
control camera description from `recording-pair.ObmX`. Run the 3:2
cases from reset for 10.5 guest seconds and the initial 16:9 cases for
5.7 seconds from `wide-fine/ready.snap`. The AUTO3 setup and DR
action files retain the menu snapshots. Observe the row states with
`--dump '0x11802c0:96;0x119f250:208'`. The enabled screen had SHA-256
`fee310627d1c5f3028dab50d957eba88ababb722373ad8e32c8812b6cb5ebf9b`
and the ISO 200 control had SHA-256
`627b5a084a155b6b3945d9bed0c12ce067556c93111143a1c0d9aa160d1c78d4`.
The tested stock states leave DR available at ISO 1600 and AUTO3.
The host rejected the catalog's focus selector event because its
electrical input is unspecified, so AF area remains untested. The
[f39 startup replay](native250-settings.md#f39-startup-and-simultaneous-availability)
separately reproduced simultaneous Clarity and D Range Priority
unavailability with a synthetic invalid settings document.

## f39 regular and Q menu ownership

The initialized f39 UI replay uses the linked Priority selector, the
linked eligibility adapter, the stock Q grid builder and the stock Q
command and property dispatchers. The fixture supplies Q focus and calls
the stock command with a decoded rear-dial command.

- With Priority OFF, the DR, highlight and shadow rows were available.
  A Q detent changed DR100 to DR200. Separate detents changed Color and
  Sharpness, each leaving the other tested values unchanged.
- With Priority WEAK, the regular query disabled DR, highlight and
  shadow only. With stale Q focus on DR, a detent redirected toward
  the NR row without applying a DR value. Color and Sharpness still
  changed independently. Selecting OFF restored DR100 without undoing
  their edits. A subsequent Q detent changed DR to DR200 again.
- With Priority OFF and stock monochrome active (family key 7, effective
  key 8), the regular query disabled Color and allowed Sharpness. A Q
  detent from stale Color focus redirected toward Sharpness without
  committing Color. A separate Sharpness detent left Color and DR unchanged.

Generate `tone_fixture` using the f39 role ELFs, `--wb-fields` and
the initialized UI fixture. From native94/test, run
`tone_capture250.py OVERLAY PRIORITY priority-q` for each role with
overlays 1 and 2 and Priority 0 and 2. Run
`tone_capture250.py OVERLAY 0 mono-q` for each role and overlay. Eight
Priority cases and four monochrome cases pass. The tests distinguish
these option-specific restrictions from the reported simultaneous
lockout. They do not measure actual camera display behavior or reproduce
the owner's ISO 1600 configuration.

### Color when returning from monochrome

The recipe close ownership Reset ELF ran `tone_capture250.py MODE 0
mono-color` with COPY and OFF. Starting in Provia, the stock setter
changed Color to key 5. In stock monochrome the menu refused Color
and its effective getter reported neutral key 4. Returning to Provia
made key 5 visible again. A second monochrome round trip supplied
neutral key 4 directly to the stock setter while Color was unavailable
in the menu. Provia then exposed neutral key 4. The existing monochrome
Q navigation and Sharpness checks passed in both modes.

This is a prepared stock UI replay invoking decoded setter calls. It
confirms stored Color can outlive an inactive film mode and identifies
a potential way for Reset recipe application to clear it without
enabling monochrome Q editing. The recipe path's own row admission
and stored-value confirmation still need verification.

The follow-up recipe adapter limits this action to Reset and to an
omitted Color field in Sepia or filtered monochrome. It verifies the
stock neutral key is in the Color table, submits it to the stock setter
and reads the stored value directly. The earlier live replay read raw
Color 8 both before and during monochrome, followed by raw Color 0
after the neutral write. Using the effective getter would have reported
neutral before the write. Preserve and explicit Color continue through
the existing path.

Two separate links reproduced Reset
`cc9b029c6d4b3567dae082dc3219f76d6cff89d0180b9828af7f9533a9eaf324`
and Preserve
`9392424650cd16c65f97e8e791926d01720e800f791871f93f26795813017b3a`.
Both passed the compiled recipe selection model on the sealed archive's
54 inputs, and the 23 host tests passed. The new UI helper replays cover
Reset and Preserve semantically and must pass before repackaging.
