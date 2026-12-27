# X-T2 adapter coverage

The acceptance scope is every exposed FujiMod function on the X-T2, plus the owner's unified recipe library, independent post-selection editing, neutral omissions with optional Preserve, startup indicator and protected camera preferences. Use Ultra Fine JPEG for daily-use acceptance and RAW+Fine for paired photographic evidence.

## Selected build components

The post-f35 control, Reset and Preserve plans target xt2-441. Their 29 selected specifications, ordered library lists and ordered object names match the private Native250 baseline plan. The baseline and all three plans have 530 object inputs, 167 libraries and an empty unavailable list. The control ELF matches the pinned Native250 control. Comparing SHA-256 for all object input files at the recorded paths gave zero differences in control and eight in each experimental role: settings.o, 65-menu_entries.o, tone_curve.o, 445-storage.o, root.o, menu_model.o, 498-lite.o and 503-isor.o. This comparison identifies the current build composition. A shared object can affect several features.

| Function group | Selected mod specifications | Acceptance observation |
| --- | --- | --- |
| Framing and view | aspect-ratio, surround-view, desqueeze, framing-guideline | Confirm picker, viewfinder/display change, and recorded dimensions where applicable. |
| JPEG and metadata | jpeg-max, noise-reduction, recipe-exif | Confirm the selected encoder behavior in original JPEGs and compare recorded metadata with the applied recipe. |
| Look and detail | card-films, film-grain/xpp, grain-texture, color-chrome, halation/xpp, tone-effects, clarity, smooth-skin, monochromatic-color | Verify independent adjustment, neutral return, interaction with recipes, and photographic effect. |
| Tonal controls and video | tone-curve, d-range-priority, f-log | Test numeric input, legitimate processing dependencies and output in the applicable shooting mode. |
| Controls and interface | fujimod, controls, menu-animations, focalized-ui | Exercise the available settings through real menu inputs, including cancel, reopen and persistence. |
| Recipe and capture workflow | recipes, lens-compatibility, disposable/xpp | Exercise recipe management and recall, supported lens behavior and the disposable-camera workflow. |
| Card and host utilities | usb-debug/xpp, sd-volume-name/xpp, date-folders/xpp | Check documented X-T2 availability and intended behavior for each exposed option under the existing host and camera procedures. |

These groups define acceptance scope. An empty build-time unavailable list does not establish exposure or working behavior. The library write gate still refuses creation. Custom 1 has passed guarded native application and receipt replay under the tested conditions. Storage evidence · Recipe and recording interactions · Owner acceptance

## Exact startup build menu declarations

After running image verification on both [startup applications](native250-startup.md#settings-restoration-pacing), run `python -B -m tools.xt2_dj.menu_inventory RESET_DIR PRESERVE_DIR > menu-inventory.csv`. The report checks both ELF identities and the menu manifest's region references. It compares item names, labels, linked parent items, surfaces, choice counts and keys, and Q-assignment declarations across the two policies. The CSV SHA-256 is `320d4e59755d38687d96dc1fd1b03346809c2d67cb80a6e2d801dd922f135243`.

Both builds declare 197 available components and 88 matching menu descriptors. Eighty have at least one direct surface. Eight have no direct surface recorded. The table is a declaration inventory. Dynamic recipe detail rows and populated Q slots still require live evidence. An item with no direct surface can still participate in a nested page or a property provider.

The measured WB provider pair reproduced the same CSV digest with
`menu_inventory --wb-provider`. Its change enables a recipe detail action
conditionally through the existing menus and adds no new menu descriptor.

The exact bank tone-effects and bank still-effects pairs report 89 matching menu declarations,
81 with direct surfaces, and 197 components. The resulting CSV SHA-256 is
`4c25fc7596b2625f7c3e269efe9b429189ee88950d8907dc3f4ce85b99455136`.
The added descriptor is OMITTED RECIPE SETTINGS. C1–C7 bank capture now
covers vignette, highlight rolloff, monochromatic color and split toning.

The exact linked still-effects pair verified recipe decoding and bank
capture, recall and reset for HALATION, MIST FILTER, grain TYPE and
SMOOTH SKIN EFFECT. Grain TYPE follows Reset or Preserve for omissions.
Stage J still needs full-board menu and rendering evidence for those
controls and the framing and control-binding groups. Card-label
formatting remains an owner-approved physical operation.
