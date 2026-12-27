# f22 startup indicator and draft editor

Offline, nondeployable. Private review inputs and earlier graphics constraints.

The X-T2 UI initialization path registers a passive overlay with the existing registry before starting the Lite timer. No additional timer, frame request, input lock or write. It requires a shooting-screen pass with a usable stock rectangle template and canvas. It cannot indicate progress before that point. The menu and other display modes suppress it. Registration exhaustion can prevent display. The 360-pixel panel sits one sixth of the way down the canvas. Geometry follows the X-T2 4.41 line object and canvas fields documented in the pinned target, with the stock type 7 backing and type 13 text convention used by tone-curve. No upstream source files imported.

The bar reserves 90% for processed directory entries, 5% for publishing and 5% for the settings receipt gate. File progress includes skipped entries. A list failure, an empty catalog, excess entries, skipped files, permanent settings failure or timer failure cannot produce a success message. RECIPES READY describes catalog and settings readiness at sampling time. It does not guarantee every feature is initialized or every recipe applies. Existing 300 ms timer ticks retire success after seven ticks from observed submission and terminal catalog errors after fourteen. Submission does not prove visibility. Card and settings waits can persist. A failed timer cannot expire its own error. No inference about owner input causing a failure.

The draft grew from 15 to 23 rows with Color, Sharpness, high ISO NR, DR, grain strength and size, Color Chrome and Blue. Each cycles through omission and its explicit values. Back discards the copy. Only the original can be applied. Persistent draft saving remains open. The generated parser defaults missing DR to DR100. The decoder now checks the resolved document for presence. Reset chooses DR100, NR 0, Sharpness 0 and Color 0 for omissions, except hidden Color on the supported monochrome and sepia keys. Preserve leaves these omitted. All originals specify DR. Synthetic coverage is essential here.

## Local checks

Use a fresh output directory with the trusted private workspace. Python 3.12 and Unicorn 2.1.4 for ARM tests. Paths are environment inputs.

```
"$BUILD_PY" tools/xt2_dj/build.py "$BASE_DIR" "$SRC" "$WORDS" "$OUTPUT"
python -B -m tools.xt2_dj.receiver "$OUTPUT" "$STOCK_ELF"
python -B -m tools.xt2_dj.catalog_check --current "$OUTPUT" "$STOCK_ELF"
python -B -m tools.xt2_dj.verify --current "$OUTPUT" "$STOCK_ELF" "$ARCHIVE"
python -B -m unittest discover -s tests -p "test_xt2_dj*.py"
```

Three receiver checks and 11 host tests passed. Both modes passed eight startup fixtures, 23-row focus and wrap, independent value cycles, draft discard, original Apply routing to a substitute, partial WB and availability checks. The startup fixtures execute registration, the registry pass, catalog tick and publication. Task admission, timer start, media, menu posting, readiness, rotation and drawing are modeled. The tests inspect generated objects, including progress widths, suppression, expiry and rotation restoration. They do not render pixels. The real overlay/cache integration and startup speed are unverified.

Both modes decoded 54 originals, with 53 observed before receipt and one Custom 1 refusal. Two menu refusals and 72 declined ISO probes per mode. Current verification seeds a published catalog for the refusal test. The unchanged historical default uses the prior fixture. Per mode 2,756 modeled grain, chrome and clarity transitions and 106 excluded Custom 1 pairs account for 2,862 orders. These are not end-to-end transitions. Synthetic records exercised explicit DR including AUTO, omitted DR, neutral Color, Sharpness and NR.

## Independent startup replay

From the repository root with Unicorn and pyelftools, only the two stock caller words are needed in this synthetic mapping. Keep assertions enabled.

```python
from tools.xt2_dj.catalog_check import exercise, checked, LINKED, Path
from tools.xt2_dj.receiver import SITE, STOCK, pack
assert __debug__
data = bytearray(0x989000)
i = SITE - 0x628000
data[i:i+8] = pack("<2I", *STOCK)
root = Path("firmware/shared/xt2-441/native250-dj-f22")
for mode in ("reset", "preserve"):
    binary = checked(root / mode / "linked.elf", LINKED[mode])
    for case, n in (("ok", 2), ("bad", 2), ("empty", 0), ("full", 73),
                    ("list", 2), ("read", 2), ("settings", 2), ("timer", 2)):
        exercise(binary, bytes(data), n, meter=case)
```

## Later owner verification

Only after exact review and separate deployment approval, record power-on, first live image, first meter, ready message, responsive controls and first usable recipe list in one continuous clip. Compare matched 0.3.0 footage if available. Check LCD and EVF, menu entry during loading, dismissal, COPY and OFF. Confirm no input blocking, stale overlay or unexpected photo effects. Check the eight new draft rows, including explicit 0, OFF and omission, then Back and reopen. Keep E/F and G–J acceptance open.

## Native pixels from the startup meter

The paired closed REC builds
rendered the exact linked startup widget on a coherent stock 4.41 OSD
session. The fixture runs stock's aux-text pass first, then the linked
draw callback. It relocates the callback and its helpers into verified
unused guest memory. Stock supplies the canvas, rectangle template,
rotation accessors, draw calls and scanout.

The 720×480 output matched unmodified stock outside the meter rectangle
at x=180–539, y=80–127. Reset rendered Loading at 61% with a 204-pixel
fill. Preserve rendered Ready at 100% with a 336-pixel fill and rendered
Starting with no fill. The Hidden control matched every stock RGB pixel.
After a native MENU/OK input opened the stock menu, an armed Ready value
left the menu frame pixel-identical to its unmodified control. The draw
acknowledgement stayed clear while that menu was open.

Use the wide Fine ready snapshot
with SHA-256 `d55650c98998e7bab8c5da57e34b3a1cce56a5fc9fa8331fa4186db2fbdcc160`.
For the witness, dump
`0x24c66b4:8;0x13d4030:2300;0x3155718:360;0x315361c:4;0x30f1680:4`.
Run `python -B -m tools.xt2_dj.startup_osd_fixture APP WITNESS ACTIONS
--role reset --phase loading`, then resume the same snapshot for 0.6
guest seconds with those actions. Compare the screenshot and the reported
memory ranges with a run without actions. For the open-menu control,
press MENU/OK at 200 ms, hold for 100 ms and take a new snapshot at 0.6
seconds before arming the meter.

These runs supply the phase word in an already initialized session.
They verify rendered pixels and menu suppression. The full startup
producer, the COPY and OFF cache paths, and physical LCD/EVF timing
remain unverified.

## Timer publication of recipe readiness

The two-recipe startup replay exposed a progress bug in both linked
roles. The catalog published both entries and the shared settings
document reached Ready. The meter stayed at Checking Settings. The
timer was calling `xt2_receipt_ready`, which requires `lite_mount`.
Only an admitted recipe transaction binds that mount, and it clears
the binding on exit.

The startup timer now uses a read-only readiness check under the
existing shared settings claim. It requires the same loaded,
unmodified receipt state as recipe admission. It also compares
current media identity and the UI restore permit before and after the
check. Recipe application still requires its existing UI mutation
and mount claims.

The verified linked applications use these SHA-256 values.

- Reset `c359c381714ae0b78043197b827d8e5d833f038b7b21455d2697a426d0180021`
- Preserve `461be41b05532336d0d818a66a6010567a7bba65d3ec0f34cd14b650348cafbf`

Both passed the modeled meter checks and the compiled white-balance
capture, receipt, mode and transaction checks. The exact pair also
reproduced the Ready pixels in the separate native OSD test.

The initialized UI replay advanced Reset through Loading, Checking
Settings and Ready with two recipes. The first Ready write occurred at
10.632 virtual seconds. Preserve used a disposable FAT32 volume with
all 54 byte-identical bundled documents. Loading advanced from
1.220 to 18.586 virtual seconds and Ready published at 18.889 with
all 54 entries visible to the catalog. Both replayed an Astia selection
on the UI task after Ready and confirmed its Kelvin mode and shifts.
They also confirmed that contention on the settings claim suppresses
the readiness check without releasing the other claim.

Generate the corresponding `tone_wake.py` with `tone_fixture --wb-fields`.
Run `startup_progress_fixture tone_wake.py startup_check.py`, adding
`--volume` for the relative FAT32 partition image of the 54-item case.
Execute the generated script from the pinned native94 fixture directory.
The phase observer records writes from the application and never sets
the phase. The fixture supplies the board startup context, virtual media
transport and selection callback. The guest interval starts from the
prepared context and cannot establish physical power-on time.

## Catalog scan wakes after SD completion

The timed scan could advance by one recipe per 300 ms poll. The linked
scanner now listens for its own Cardio completion and posts one decode
wake to the UI task. Duplicate completions share a queued wake. The
catalog scan uses the same exclusion from both the timer and UI paths.
Receipt sampling, exposure maintenance and save handling stay on the
existing timer. That timer also covers a refused UI post or a wake
delivered while the timer owns the scan.

The shutdown drain accounts for both the queued callback and the task
posting it. A wake delivered after shutdown admission closes cannot
start a scan.

On the same 54-recipe virtual card, Preserve completed the file scan in
0.678 virtual seconds from the first Loading phase to processed file 54.
The 300 ms polling build took 17.366 virtual seconds for that interval.
Ready moved from 18.889 to 11.027 virtual seconds from the prepared
context. The settings restore remained the longest part of the run after
that change. The replay observed 55 UI scan wakes, then confirmed Astia
through the linked recipe selection. Reset passed the two-recipe startup
fixture with three UI scan wakes.

The full catalog replay uses the same `startup_progress_fixture` command
above. Its bounded scheduler allows the UI and media queues to drain
more than twenty switches during the faster scan. The modeled catalog
checks also passed duplicate completions, a refused post, a wake while
the timer owns the scan and shutdown with a wake queued. All 22 targeted
host tests passed.

- Reset application SHA-256 `565f4954e64e3ff36faa0d4dbb02e39af7727322c37eb6e94acfe08b080b1296`
- Preserve application SHA-256 `f330e9cda22506cdc388ba32766cad63fde7fe17ec651b92d39f74236cfcf31f`

## Settings restoration pacing

Once the catalog finished early, the startup trace still showed 25
settings sections restoring on the UI task, roughly one per 300 ms.
The existing handoff delivered one section, then resumed the ordinary
settings timer. The new scheduler uses a single 30 ms interval after a
completed section with a current restore permit. Every section still
returns to the timer and stages the next UI claim separately.

The same scheduler handles an initial open, a deferred or stale UI
callback, formatting, and normal settings work at their existing pace.
The short interval is consumed on the next timer start and uses the
existing timer handle. `settings_pacing_check` passed ordinary resume,
one shorter interval followed by the ordinary interval, timer refusal
and recovery, and inline timer delivery on both linked roles.

On the same 54-recipe Preserve fixture, the linked scan completed in
0.678 virtual seconds. The span from the first to the last of the 25
settings section calls was 0.827 virtual seconds. Ready moved from
11.027 to 4.063 virtual seconds from the prepared startup context.
The first Astia selection applied successfully after Ready. Reset
restored the same 25 sections in 0.800 virtual seconds with the
two-recipe fixture and also applied Astia after Ready.

The exact applications passed the catalog, startup meter, compiled
white-balance and 22 targeted host tests. Use the same
`startup_progress_fixture` invocation as above. It now records the
section span in addition to the meter stages.

- Reset application SHA-256 `0dc4a8d315ebd8d2dc095ca58ee6a29dd02b3a341561ddc247b7c24dd3e6b7bf`
- Preserve application SHA-256 `da25669b63f33b92ec14f4ab7062b2c7429ed9b880a94dca9363dc39048f8fdf`

### Regressions on the restoration-pacing builds

Run `verify --wb-fields` and `tone_check --wb-fields` with the application
directory above and the existing pinned stock ELF and Native250 archive
for `verify`. Preserve now queries the active white balance before filling
omissions. The isolated recipe fixture supplies Auto 0/0 at the stock
getter boundary. The linked selection and normalization still execute.
Reset and Preserve each decoded 54 originals, retained 21 luma-off
requests, and accounted for 2,756 modeled ordered transitions and 106
measured-WB holds at the pre-receipt boundary. The separate measured-WB
native replays cover successful application through a current receipt.

The extended `verify --wb-fields` check on those exact ELFs also models
the 106 original orders through Custom 1 with a current renderer assumed.
It invokes the compiled normalizer on the unchanged Custom 1 recipe,
then composes the same 12 creative fields under both policies from the
same two initial looks. All 2,862 orders per role match the document
oracle. The 106 pre-receipt holds and the explicit Auto-copy control
remain separate. This model supplies renderer readiness and does not
execute consecutive native transactions. The separate
`wb_transaction_check` still passed four accepted transactions, six
partial or failure cases and two provider refusals per role.

Both roles passed the Tone Curve draft sweep, limit, refusal, confirmation,
reopen and Back checks in both fixture overlay modes. Run
`jpeg_retry_check` on the same ELFs with the pinned stock request and
bounds records
for both attempts. Ultra Fine changed the primary scale from 31 to 16 and
preserved the stock retry at scale 89 with the original target and ceiling.
Seven modeled JPEG cases also passed per role. These checks exercise
compiled providers and existing fixtures. Native menu input, persistence
and photographic output still require their own evidence.

## Sealed Reset ZIP on the cold SD path

The virtual FAT32 reader recovered all 56 files byte for byte from the
card supplied to the existing Native250 cold replay. The image used a
fresh virtual copy of the reference card with the exact Reset boot file
from ZIP SHA-256 `8e6d97d3db29be5a916f2793c2748f70a91eb9899b4f4e4d823616f65b3f6d54`.
Only allocated sectors and filesystem metadata were carried into the
emulator. The sparse image SHA-256 was
`c44b7777cd5cc96c4f06210915902648cb9e40aee1b0041ee29ee788dad49710`.

The strict cold emulator drove its existing SD button chord. The first
nonuniform display arrived at tick 563,382,270. Both application cores
entered, and the candidate ran its native startup and shorter restore
timer path. A live 4 KiB code sample matched the ZIP bytes. REC showed
54 published recipes, restore permit 26 and settings failure zero.
The virtual controller reported 58,367,488 SD read bytes by that point.
The replay ended at tick 1,325,541,510 without an execution refusal.
The flash model and original card files were checked for changes after REC.

The startup meter was already at phase 13 (`DJ_HIDE`) at the first REC
sample. These observations cover cold execution, catalog publication and
settings restoration. They leave the Ready frame and the first real menu
selection unobserved, and do not give a physical timing comparison.

Private evidence is under `~/native250-matrix-dj/startup-cold.nbcqGk`.
The runner adaptation and invocation script SHA-256 values are
`d3d01f8f61bf9590aa27b61ae26cd4af02b3127278311cc246b0887e06ed1097` and
`cf68371940f7383780c4d5b5364106a8c6dfc1055c50ba686a03dfa04b9c54b3`.
It retains the previous replay's strict device configuration, checks the
exact ZIP, verifies the virtual FAT inventory, and samples the linked
settings and catalog state without calling application functions.

### Ready draw and first menu entry

A second cold replay of the same ZIP confirmed `dj_seen=1124`,
`dj_hold=7`, and `dj_meter=3328` at REC, with zero scan and list errors.
The linked renderer sets `dj_seen` after submitting its draw objects. The
Ready word therefore reached the renderer and retired normally. The
replay did not retain a frame from that interval to confirm the pixels.

Modeled MENU/OK and directional controls then opened the rendered Image
Quality menu. The recorded frames show LOAD RECIPE with the SD CARD value
between SHAPE & ASPECT and ROUGHNESS. The interactive replay timed out at
step 28 with no applied recipe. The last applied index remained unset and
the apply count stayed zero. This run verified normal menu rendering and
navigation to the recipe row's neighborhood. It did not establish
whether that row accepted selection.

Private run `~/native250-matrix-dj/startup-cold-menu.81YDUA`. The replay
script SHA-256 is
`5dfc73aa12f09088167778ac418b1b3b77fdde590060bdc14fb96b9b27d2ca6c`.
At step 24 the frame highlights SHAPE & ASPECT and shows LOAD RECIPE one
row below. At step 25 the captured frame highlights ROUGHNESS. Input and
display can be out of phase here. Use the linked menu and display state
alongside settled frames before classifying the intermediate event.

### Astia's first selection after cold start

A fresh replay of the same startup ZIP retained the normal highlighted
LOAD RECIPE row after a settling interval. MENU/OK opened the 16-row
choice page. Down selected Astia (Fuji X Weekly), and MENU/OK opened its
individual detail. Up and MENU/OK on Apply Original selected catalog
index 1, reported 13 settings applied and left the partial flag clear.
The result remained stable through Back to shooting and the final menu
close. The strict run ended without a refusal and verified the original
card files and modeled flash again. This run did not inspect a saved
settings receipt or photograph the output.

The replay again showed that the Ready draw retired normally. It did not
retain the visible Ready frame. This confirms the first usable recipe
selection with modeled physical controls, stock UI dispatch and rendered
chooser and detail screens in one uninterrupted cold startup. It covers
the preceding startup ZIP and does not qualify later package hashes.

Private run `~/native250-matrix-dj/startup-cold-focus.Z9SqTC`. The runner
SHA-256 is `c78a4a60e7fc414c3d37d78fa18295fafcef973633859fa3858b66fabba2dc70`.
The checkpoint with LOAD RECIPE highlighted, before opening the chooser,
is `retained/menu-27.checkpoint`, SHA-256
`fb3ac2ef9b9fcb269b4c6d78278a83fb3d832a605603439eecf13f9f32068fad`.
Frames 27, 30 and 34 record row focus, list, and detail respectively.
Step 37 records the accepted selection and step 39 the return to shooting.

### Visible Ready on the bank still-effects ZIP

The strict cold replay of the bank still-effects ZIP
retained the first LCD frame after the Ready submission and four later
frames. The first retained frame still said CHECKING SETTINGS. At
instruction 2,905,000,000 and virtual tick 789,408,381 the LCD showed
RECIPES READY and a full progress bar. All four later observations
matched RGBA SHA-256
`93e95d3e214c862fdd18f87faa90489f080bb4b935b067a48c5104681a4122e9`.
The indicator then retired at instruction 3,080,000,000. The guest
loaded all 54 recipes with no settings failure. These are model timings.
Physical time to first image and Ready remain owner checks.
