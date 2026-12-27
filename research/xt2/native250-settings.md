# Native250 f34 shared settings

Offline X-T2 4.41 #763. Build provenance and [unchanged stock reference](native250-streams.md). Only FFBOOT.BIN differs in the 56 members versus f33. Existing settings, physical media and Native250 untouched.

## Reproduction

Repeat the [build](native250-startup.md) and [f33 fixtures](native250-dials.md) with fresh f34 output. From the same private native94/test environment, Python 3.12.3 and Unicorn 2.1.4

```sh
set -e
python -B -m tools.xt2_dj.settings_fixture "$B" "$OUTPUT"
for role in reset preserve; do
  for variant in off weak invalidCL invalidDR; do
    python -B "$OUTPUT/$role/settings_$variant.py"
  done
done
```

Pinned wake driver and the same modeled task, RAM, dispatch, virtual time and virtual FAT assumptions as the earlier input fixture. Change only the in-memory SETTINGS.JSN entry length and two synthetic sectors in the pinned pair fixture. No menu states forced in these eight boot probes. These are observations after software ticks, not elapsed camera time. Document readiness precedes receipt and display readiness.

## Findings

On f33 Reset a loaded Clarity +5 with DR Priority OFF or WEAK allowed all 11 Clarity values and four Priority choices at the linked callbacks under the fixture stock state. Selecting WEAK can legitimately restrict DR and the two tone rows through the Priority row rule (property 6, rows 0x1c, 0x20, 0x21). This rule alone does not disable Clarity or Priority. No owner settings file was examined.

A Clarity value of 6 or WEAK without saved_shadow caused -22 during shared restoration on f33 Reset. The same two inputs on f34 keep the shared document in state 1 through step 55. The settings failure flag is set and the restore permit is zero. Clarity fails at index 2 before Priority registration completes. Priority fails at 19 even after successful Clarity decode. A successful earlier decoder is insufficient because x70_settings_load_status also checks document readiness. The valid controls reach state 2 with permit 26 at step 32. This demonstrates one way for controls to become inaccessible. It does not establish the owner's file was malformed, the camera produced a malformed section, or all disabled controls share that cause.

The linked settings path runs xt2_restore_section, section_error and reset_section. A shared reset calls xt2_owner_uncertain, which fences effects. Preserve that safety behavior. When startup observes shared failure, the new meter identifies one registered, found section with both applied and last error −22. Clarity yields phase 11 and Priority phase 12. Ambiguous, absent, stale, pending or inconsistent errors stay generic. Settings failure has priority over recipe counts. This is a diagnostic only during startup. It neither repairs an untrusted document nor monitors after the meter is hidden.

## Other checks

The catalog harness independently checks the labels CLARITY LOAD ERROR and DRP LOAD ERROR, generic fallback, menu suppression and retirement with substituted overlay calls. No physical presentation claim. Both roles use the storage checks with the f34 directory. Boot and capture checkpoints for the separate input replays have state.json hashes 8a59d782b423aa55367394c03f9fb1e174188cbf9e07d6b96e89c9209c99169d and 76a4d35201552013337bb9e1d97f139ca7335f2114eb90503c9e82807bf2696e in Reset and Preserve order. Existing [owner verification plan and holds](native250-dials.md#owner-checks-after-clearance-only) stand. Record any startup error verbatim at eventual clearance.

## Missing and incomplete settings on the post-f35 candidate

Two cold-start comparisons in each MENU_HINT image varied only the synthesized settings document. With `{}`, both section decoders accepted the absent sections. The shared document reached state 2, restore permit 26, and the linked predicates enabled all eleven Clarity values and all four Priority choices. With `{"d_range_priority":{"mode":0}}`, Clarity accepted its absent section, but Priority rejected the incomplete saved snapshot with −22. The document stayed in state 1 with permit 0, diagnostic phase 12, and both predicates disabled every choice.

The linked Priority encoder is already covered by the [four-property round-trip checks](native250-priority.md). A partial OFF record is a synthetic input. Its provenance on a physical card is unknown. The experiment does not justify accepting an incomplete snapshot or resetting the owner's configuration. The next physical comparison should record the startup diagnostic and the same options in I.Q. and Q during one session.

Generate the checks using `python -B -m tools.xt2_dj.settings_fixture "$B" "$OUTPUT" --menu-hint` with the pinned Reset and Preserve linked applications. From the private native94/test directory run `"$PY" -B "$OUTPUT/$role/settings_absent.py"` and `"$PY" -B "$OUTPUT/$role/settings_invalidModeOnly.py"` for each role. These checks invoke linked eligibility predicates on the stopped task. They do not exercise either menu's input path.

The full recipe regression also ran against these same MENU_HINT applications. Run `python -B -m tools.xt2_dj.verify --menu-hint "$OUTPUT" "$STOCK_ELF" "$NATIVE250_ARCHIVE"`. Each role redecoded all 54 creative copies and retained 21 luma-off requests. Of the 2,862 ordered original pairs, 2,756 have modeled creative-field outcomes, including 206 requiring REC menu ownership. The other 106 involve the held Custom 1 original. Replacing Custom 1 with Auto in a separate copy is an explicit user edit and gives no additional original-pair passes. The linked ISO hooks declined all 72 tested overrides per role. Twelve companion host tests passed. These counts describe linked requests and their modeled composition. They do not establish physical rendering or release readiness.

## f39 startup and simultaneous availability

Repeat the pinned wake fixture with `--f39` and the candidate Reset and
Preserve ELFs from the f39 provenance. In both roles the empty settings
document and the valid WEAK snapshot containing saved DR 1, highlight 5
and shadow 6 reached shared state 2 and permit 26. The valid snapshot
restored all four Priority fields. All 11 Clarity options and all four
Priority options passed their linked predicates in both controls.

The synthetic mode-only Priority document still fails closed in both
roles. Clarity's absent section loaded successfully, but Priority
returned −22 and kept the shared document at state 1 with permit 0.
The startup diagnostic was phase 12 and both sets of predicates returned
all zeroes. This reproduces simultaneous unavailability independently
of the ISO selector. The user's actual settings document was outside this
experiment. Preserve the readiness fence and obtain a startup diagnostic
if the symptom recurs on the reviewed candidate. [Stock ISO comparison](native250-priority.md#stock-drive-aspect-and-auto3-isolation)

The runs are in `~/native250-matrix-dj/f39-settings-dr.L7CY` in the
role directories. Generate with
`python -B -m tools.xt2_dj.settings_fixture "$B" "$OUTPUT" --f39`.
From native94/test run `settings_absent.py`, `settings_invalidModeOnly.py`
and `settings_negative.py` in each generated role directory using the
same fixture environment.

The rest of the f39 sweep finished for both roles. Incomplete Priority,
invalid Priority key and invalid Clarity documents all produced the
expected failure state, while complete OFF and WEAK controls restored
successfully. All eight cases per role passed the expected-state checks.

## Availability on the startup restoration builds

Run the same pinned fixture with `--startup` to select the [exact Reset
and Preserve restoration-pacing builds](native250-startup.md#settings-restoration-pacing).
In both roles, the absent sections and the complete WEAK record with
negative tones reached document state 2 and permit 26. Every Clarity and
D Range Priority choice passed its linked availability predicate. The
synthetic mode-only Priority record again reached phase 12 with permit
zero and both controls unavailable. This confirms that faster restoration
preserves the failure diagnostic. The fixture does not identify why the
owner's camera greyed out both controls.

## Explicit Priority OFF without an override snapshot

Both measured-provider builds reproduced the simultaneous lockout
from a synthetic `{"d_range_priority":{"mode":0}}` document. The same
fixture restored a complete WEAK record and enabled all 11 Clarity
and four Priority choices. This identifies a way an unambiguous OFF
record can disable both controls. The owner's actual document is unverified.

The X-T2 adapter now accepts a single numeric `mode: 0` field with
the same behavior as an empty Priority record. On a card change it
requests OFF and preserves the live override's snapshot for the
stock restore call. Active modes still require complete snapshots.
Unknown fields, strings, duplicates and partial mixed records remain
invalid. The modification does not change the loaded-settings fence.

Both revised ARM applications passed 784 full Priority round trips,
the cold and card-change OFF tests, invalid-record checks and all
11 Clarity codecs. The complete stock receive and WB regression
also passed against both new linked applications. Run
`python -B -m tools.xt2_dj.priority_check OUTPUT --priority-off-compat`.

The prepared startup fixture replayed the identical OFF-only document
in both new roles. Each reached document state 2 and restore permit
26 with no settings failure. All 11 Clarity and four Priority choices
were selectable. The preceding builds rejected that same
document at phase 12 and disabled both sets of choices. The fixture
supplies a virtual FAT record and stock task startup state.

The private measured-provider
link plans were reused with only the regenerated `445-storage.o`.
The two build directories produced byte-identical ELFs and archives.
Both roles passed image verification. Reset composition recorded
248 stack reviews, zero failures and 314 declared application words.
The previous FFSYS.BIN and 54 recipe files matched the new archive.
The previous and new FFBOOT.BIN bytes matched outside the declared
application regions and patch words. Both roles retained the same 88
menu declarations, 80 direct surfaces and 197 component declarations.
Both also passed seven Ultra Fine request controls and the captured
stock primary and retry requests. Ultra Fine still lowered the primary
JPEG scale from 31 to 16 and preserved stock retry scale 89.
These checks cover menu declarations and encoder requests.
The new FFBOOT.BIN SHA-256 is
`6fd74f0558de9d67f199f83c8b243832354dff1502b4395105db734532396748`.
The offline ZIP SHA-256 is
`e09c485a46109c4f11090f04828d111b3af691e255748e296d5668a6f9cc3213`.
Independent review and physical acceptance remain open.

The private build directories are `priority-off-compat.z8ngbW`
and `priority-off-repro.DZNgxM`. The rebuild script
SHA-256 is
`86599a47a32080a940d9135e8a8b9499f79675882c856628d564c866f44dd105`.

### Cold boot with the OFF-only record

A fresh strict board booted the exact Reset ZIP on a disposable
FAT32 medium containing all 56 original archive members and the
synthetic OFF-only settings document. The virtual medium SHA-256 was
`af3a1c267aa17554e723405392422562c12459f3497840e95b16e5a3476d4039`.
The candidate registered 54 recipes, reached settings restore permit
26 and reported no settings failure. The linked state read Clarity 0,
Priority ready and Priority OFF. Native Q opened and closed. The
saved document still matched SHA-256
`eb1cfba9cba62963a2c1b12b478d911027bd47feefa267396f6a07b9273b1b2b`.
The original card files and virtual flash passed their integrity checks.
Choice eligibility for all 15 options comes from the prepared startup
tests above.

The private run is `priority-off-cold.gOVrWd`, runner SHA-256
`11f96597f1701ccdfc37d6b77a69ebd57554485b26d39293b6ba9d4773f0c0c1`
and log SHA-256
`39923453d9292671e210d80f51cd4e14726ab9fd055b9fe3bf5f4f4587a12159`.
The inherited `last_recipe` debug address was stale after relinking
and is excluded from the result. This run did not select a recipe
or take a photograph.
