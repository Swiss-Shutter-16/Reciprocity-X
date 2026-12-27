# X-T2 phase 1 recipe storage and startup evidence

The firmware-side snapshot API now validates an owner-entered name and encodes
the effect it actually reads for the supported fields as a new unprotected
version-1 recipe. The native Add Recipe menu and SD writer remain incomplete.
The writer gate is closed. The checked stock operations stop short of a
successful exclusive create and non-replacing publication on native SD.
The host contract tests check the proposed sequence and its recovery decisions.

Base `c66cae6e79eea5eb1d33219ea831b9dd03236369`. The existing W14 reference ZIP is
`f30bcee4fdf72e894675a39a13569e0eef766bdd7c2e87f84201c13dbbba2321`.
Its 54 recipe members all had valid short `.JSN` names and `protected: true`
when decoded locally. The retained inputs and output logs stayed in private
scratch. This work is offline and nondeployable. Parity plan · Reference ZIP

## Native snapshot and gate

- `dj_capture_current_recipe` is a read-only UI-task preparation callback. It
  uses the existing detail name predicate and encoder and requires REC menu
  ownership and settings readiness. It snapshots the named film, stock Color,
  Sharpness, NR, DR, WB mode/Kelvin/shift, fractional tone, Clarity, grain,
  Color Chrome and FX Blue. The caller must provide an owned output buffer and
  discard it on a zero return. Existing detached copy serialization now
  explicitly emits `protected:false` for the new document.
- The MVP refuses values it cannot faithfully encode at this boundary,
  including active Priority, measured WB, nonneutral additional tone and still
  effects, and active extended NR. This avoids saving an incomplete recipe
  that would clear active photographic settings on recall. W18 owns the Add
  Recipe menu, text-entry lease and confirmation. The existing detached Apply
  and tone paths were outside this change.
- `--storage-mvp` builds the preparation change on the private Native250 baseline.
  It is opt-in to preserve historical W14 build use. Both roles compiled with Arm GNU GCC 13.2.1 and linked with the gate
  closed. The capture callback is present in the compiled Lite objects and
  is discarded by the linker until a UI owner calls it. The existing
  serializer and gate remain in the linked ELF. No SD package was composed.
  Reset Lite object SHA-256 `67eaad70eb75b0658981a2343301d0f3727e10cc4e6f213267d03155b2527a97`.
  Preserve object SHA-256 `84f6737780b63e16d6d0a9c58839c8f061cb044c1d3e29b8a411f71b9bce79ca`.
  Reset linked SHA-256 `76f3914630f290f343fc11bbb70957624e1edf81b00042597233763f7562f675`.
  Preserve linked SHA-256 `ad640ca6d5f111c220dda4cc2a47814df0833a2ace3f6c0556fe6dc4cdc1aa5a`.
  The 42-test X-T2 suite passed. Test log SHA-256
  `fda124adcbdaa37d8f1cbd2881f573b3813df98c4de031e2817038bbeae4c63d`.
- The actual firmware write gate in `save.inc` remains false. Existing
  stock mode 1 can replace an existing name. Existing linked lookup admission
  rejects observed late collisions, but neither it nor the checked write call
  proves exclusive creation, a common-card insertion through the full I/O,
  or ownership across the final directory lookup and rename/publication.
  Existing close tests show directory metadata submission on an already
  allocated entry. They do not provide a published-new-file durability receipt.
  Prior stock and linked traces

## Authored transaction and cut results

`recipe_publish.py` documents and exercises the storage boundary with a
synthetic backend. It validates the version-1 snapshot, the 31-byte printable ASCII
name, payload limit, known typed fields and permitted stock overrides.
It checks the existing 54 entries against a trusted manifest and uses the
72-entry catalog limit. Display names stay in JSON. Generated `DJnnnnnn.TMP`
staging entries do not match the existing `*.JSN` scan pattern.

The protocol calls exclusive stage open, write/close, data sync, readback and
validation, then a medium-bound non-replacing publish with a directory count
check at execution. Directory sync and final readback precede success. The
backend must pin the selected insertion for each operation. A failure after
publication starts can leave a complete file on the original medium, and the
old request needs reconciliation before a retry.

The model injects nine cuts and nine removal points. Durable partial staged
data, full data store, full directory, ambiguous case-folded names,
protected-byte changes, readback mismatch and late-writer conflicts are tested.
Every cold outcome contains all 54 unchanged protected entries. Before the
authored directory sync, only the staging name may survive. After it, cold
readback exposes the complete validated final file. These results establish
the transaction contract **within the authored model**. Native FAT rename,
metadata ordering/atomicity, flush semantics, and interruption during native
creation/publication remain unrun. A whole-entry publish and a durable metadata
boundary are deliberate model assumptions and cannot justify opening the gate.

The existing settings replacement helper is also insufficient for a recipe
create. Static inspection of the retained Native250 SDK
`decomp/mods/lib/cardio-replace/replace.c` shows that it writes and reads a
distinct temporary payload, then submits an ordinary target write. The
helper provides evidence for staging a settings replacement. A late
destination or write interruption still needs separate recipe evidence.

The same nine recipe cut cases were rechecked with the exact 54 member bytes
read from the pinned ZIP, without exposing their contents. All 54 cold files
remained byte-identical at every cut. The seven cuts before directory sync
exposed zero user recipes. Cuts at directory sync and confirmation exposed
one complete user recipe. The private report `protected-payload-witness.json`
has SHA-256 `92bba1e1aaed7dd42640229be5296cd553bddcba94d011e9fc917dce1545cdc9`.
This is still the authored backing-directory model.

The stock ELF recheck with Unicorn 2.1.4 passed the two storage-image
lookups/overwrites, modeled refusal cases and the sector-write/handle/status
and delete checks. Stock pinned SHA-256
`cd8a2925dc880d947a0b09de411df16b8facb827e9a58bbf51c243f20021dcee`.
Receipt `$HOME/xt2-p2-boot.9fJJHA/stock-storage-scope.log` SHA-256
`b77ca1dade55f712aefab8c92eb7683ed31768d3b2f47658f0a06d13745f96d3`.
The stock-only recheck stops before the creator mutates media. The separate linked native result is recorded below.

## Bank receipt and carried cuts

The offline bank scorer requires the intended complete 256-byte stock record,
the cold SD row, and its existing W14 binding. Equal extension bytes alone
cannot satisfy it. The tests refuse 512 partial-record states over old and
erased-like byte patterns, plus missing or mismatched members. These are input
faults for the scorer rather than a guest NOR erase or partial-program model.

The retained W10 cut CSV was rechecked locally. Of 227 exports, 32 have cold
probes: 11 old, 16 mixed/corrupt and five new. The remaining 195 cold probes
are unrun. SHA-256 of `native-film-ordinary-final.csv` is
`9eefb3feb79f6f1d9aa03f41fe0c4127272245df857526710797577007a18a3b`.

The exact W18 clean-card C1 save/recall remains the retained evidence for an
uninterrupted dual-media save. The extension OSD ticket indicates extension
readback only. A positive stock save-completion signal at the corresponding
transaction and a native save that schedules an actual NOR erase remain open.
The current device applies whole NOR operations at synthetic deadlines, so
partial-program and torn erase remain native model gaps. [W10 model and cuts](native250-powercut-durability.md) · W14 binding and additional cuts · W18 clean-card C1

## Boot timing

The host instrument emits the first observed milestones for cold start, first
display, stock REC and complete library with settings ready. It uses existing
strict replay checks. Output describes guest instructions and virtual ticks,
with the preceding observer sample, for comparison between identical replay
setups. It does not convert either counter into the owner's stopwatch time.
On a physical test the same phase names mean power-switch action, first
nonblank LCD, REC usable, and the ready library. Compare cold starts only.

The final capped replay of the **existing exact W14 ZIP** passed from an
unseeded virtual card. Its loader, media and input route are the retained
W18 strict fixture.
The read-only instrument observed:

| Phase | Previous sampled instructions/ticks | First observed instructions/ticks |
| --- | --- | --- |
| Start | — | 0 / 0 |
| First LCD frame | 2,220,000,000 / 560,423,080 | 2,230,000,000 / 567,610,705 |
| Stock REC | 2,230,000,000 / 567,610,705 | 3,404,000,000 / 995,405,026 |
| Ready library, 54 recipes | 2,230,000,000 / 567,610,705 | 3,404,000,000 / 995,405,026 |

REC and ready-library were first verified at the same checkpoint. That gives
a sampled upper bound for both and cannot order their exact transition times.
The generated driver `timing-p2-final.py` SHA-256 is
`2da067c7f89067b62261a562485bf2976cecec222986a005a79626d21658172c`.
The private log `$HOME/xt2-p2-boot.9fJJHA/replay/timing-p2-final/run.log`
SHA-256 is `e0e2bf3d8d472cd9c8d773c9dc39e8c5f4409496a2133031faebeefeafd1e688`.
The runner exited successfully. It observed only the retained candidate, so
new snapshot behavior was compiled and host-tested separately.

## Commands

Run from the repository root in Ubuntu 24.04. The examples use private
scratch under `$HOME`. The linked compile is offline and no candidate
is installed.

~~~bash
M="$HOME/xt2-p2-boot.9fJJHA"
STOCK="$HOME/.cache/nikonmod-load2/stock-ref1/xt2/tools/firmware/xt2-441/xt2-441.elf"
PY="$HOME/tone-audit.IhCSU7/.venv/bin/python"
systemd-run --user --scope -p MemoryMax=4G -p MemorySwapMax=0 -- \
  taskset -c 0-3 "$PY" -B -m tools.xt2_dj.handle_check "$STOCK" > "$M/stock-storage-scope.log"
systemd-run --user --scope -p MemoryMax=4G -p MemorySwapMax=0 -- \
  taskset -c 0-3 "$PY" -B -m unittest discover -s tests -p 'test_xt2_dj_*.py'
SRC="$HOME/.cache/nikonmod-load2/wb1-shutdown-7891676929/size6-7919182025/src"
PARENT="$HOME/native250-matrix-dj/custom-bank-menu-fix.n1Alby"
systemd-run --user --scope -p MemoryMax=4G -p MemorySwapMax=0 -- taskset -c 0-3 \
  env PYTHONPATH="$PWD/tools" TMPDIR="$M" PYTHONDONTWRITEBYTECODE=1 \
  "$SRC/.venv/bin/python" -B -m xt2_dj.custom_bank_menu_build \
  --creative-draft --storage-mvp "$SRC" "$PARENT" "$M/fresh-storage-build"
python3 -B -m tools.doc_check
~~~

Starting from the private W18 replay fixture, retain `run.sh` and link
its `card-files`, `required-offsets.json`, `w9.sparse` and enclosing `build`
directory read-only in scratch. The timing-only driver ends after the
catalog milestone, before the bank menu input loop.

~~~bash
python3 -B -m tools.xt2_dj.boot_timing_driver "$HOME/xt2-w18-owner/replay/run.py" \
  > "$M/replay/timing-p2.py"
systemd-run --user --scope -p MemoryMax=4G -p MemorySwapMax=0 -- \
  taskset -c 0-3 env RUN_SCRIPT=timing-p2.py bash "$M/replay/run.sh" timing fresh-timing </dev/null
grep -a '^P2_BOOT_TIMING ' "$M/replay/fresh-timing/run.log"
~~~

## Phase 2 · Naming and publication without an exclusive-create opcode

**Decision.** The best next path is one directly created file with an
absence check inside a proven filesystem-owner lease, then close, reopen and
compare the complete bytes. A second pathname opened in stock mode 1 would
require the same guarantee. The reference tests use an authored lease. The
candidate still needs evidence for that lease and a durable catalog receipt.

### Corrected native evidence

The phase-one stock-only recheck stopped at the creator and refusal boundary.
The earlier **linked** fixture goes further. Re-running both exact drive-fence
role ELFs reproduced guarded create, write, close and reopen in both slots
with simulated sector transport. It also reproduced the two-cluster cuts,
existing-entry refusal, abandoned-bank refusal, and drive remap refusal
at acknowledgement and close. The linked guard at `0x96cbfc` / `0xa6cbfc`
checks the final native lookup result before letting a missing entry reach
the creator. It refuses an existing entry before removal. The fixture
supplies admission, cache replies and sector transport. Native replay · Drive fence

Directory and both FAT copies can survive while an acknowledged data sector
is lost, pointing the new filename at stale bytes. An unsuccessful native
save can leave unpublished allocations. Interrupted FAT32 states

### Which writers must be excluded

| Writer or operation | Evidence and admission implication |
| --- | --- |
| Add/Copy worker | The checked save job, local claim and admitted token serialize this mod's own activity. Another Cardio owner can still run. |
| Stock still/movie writer, including work queued before menu entry | Stock recording uses an asynchronous recording path. Ordinary capture names are outside the reserved recipe range. Allocation and directory-cache work still share the card. Holding the UI task or keeping the menu open does not drain those requests. |
| Other extension writers, including settings and bank saves | The measured-WB storage witness shows sector submission on core 0 and application callbacks on core 1. Settings use a distinct name. Already submitted requests outlive the UI decision. |
| Reassign, remove or reinsert media | The linked drive fence refused tested visible remaps. Unobserved swaps and already submitted requests still need execution-time insertion ownership. |
| Format, import or any host-exposed filesystem path | These paths must be demonstrated absent under the proposed session mode or covered by the same lease. The current fixture does neither. |

The observed stock lock `0x47` brackets token allocation and release. It
does not establish common ownership across lookup, create, write and close.
The lookup guard protects an entry that is already visible when stock searches
the directory. The residual window starts after that lookup and ends when
creation owns the directory slot and file identity. Token and core traces

### Direct publish and recovery contract

1. Accept a validated current-settings snapshot in memory. W18's UI calls
   `dj_capture_current_recipe(out, cap, name)` and discards zero-length results.
   `dj_add_recipe_commit_available()` is the separate capability query and
   returns zero even when the legacy-copy fixture enables its write gate.
2. Acquire the filesystem owner's lease for one insertion and drain earlier
   work. Validate the 54 pinned presets, take a fresh directory listing and
   compare case-normalized FAT names. Derive a start from the snapshot SHA-256
   and probe distinct `DJ8nnnnn.JSN` names. Refuse duplicate aliases, a changing
   listing and overcapacity. The hash selects the probe order. The enforced
   lease plus observed absence supplies uniqueness.
3. Open the selected name once through the existing late collision guard.
   Close the originally admitted handle, reopen read-only, validate JSON and
   compare exact bytes. The authored counterexample permits a competing
   create after the final list. Legacy write-open replaces that file and
   verify-after still sees the expected new bytes. A second mode-1 operation
   to publish after staging would have the same hazard.
4. End each managed JSON payload with a format marker and a name-bound
   full-payload digest. This rejects truncation, ordinary stale corruption and
   copies under the wrong name. A previously valid sealed file at a reused
   name can still pass. Cold catalog admission therefore also requires an
   independently persisted expected digest or an equivalent durable placement
   record. The prototype tests both absent and mismatched receipts. Native250
   has no proven transaction for that record.
5. Before directory publication, an interruption can leave data or FAT
   allocations. After publication the file may be complete, partial or
   stale. Report success only when file and receipt are durable. Preserve
   pre-existing names in the reserved range byte for byte and settle their
   catalog visibility before adopting the range. Leave any incomplete managed
   files quarantined and any `.TMP` files outside `*.JSN` scanning. A marker,
   filename or successful readback alone never authorizes cleanup by pathname.

The authored tests cover pre-existing names, including a lower-case alias,
a queued same-name writer, a change before open, the post-lookup counterexample,
and cold cuts with matching or absent receipts. A directly created `.JSN`
can avoid a native exclusive-create opcode if the actual filesystem owner
enforces the transaction lease and the next build proves recovery. The
preallocated two-bank alternative has a useful host durability contract
but would require a separate way to materialize the new `.JSN`.

**Activation record required.** The unresolved risks are a competing or
replacement entry after the last lookup and a previously valid payload
reappearing after the new write is lost. Any residual-risk decision needs a
stated admission mode, independent review of the exact candidate, and the
owner's explicit approval of that hash. This draft implements the reference
contract and UI capability query with no native activation.

### Reproduction

~~~bash
M="$HOME/xt2-p2-boot.9fJJHA"
STOCK="$HOME/.cache/nikonmod-load2/stock-ref1/xt2/tools/firmware/xt2-441/xt2-441.elf"
LINKED="$HOME/native250-matrix-dj/recipe-drive-fence.QExHPD"
PY="$HOME/tone-audit.IhCSU7/.venv/bin/python"
systemd-run --user --scope -p MemoryMax=4G -p MemorySwapMax=0 -- \
  taskset -c 0-3 "$PY" -B -m tools.xt2_dj.handle_check "$STOCK" --linked "$LINKED" \
  > "$M/phase2-linked.log"
~~~

The linked storage receipt SHA-256 is
`7b1810afaf16863006ed5695990c7e13e18fcec5651ec1cfb84d2add6ca45490`.
The exact drive-fence Reset and Preserve ELF hashes are
`0d85261cdd814e30fe74d9e95eddda5da0aac9c2ac8c933c99bc2ff28571806c`
and `7e64466e5800877f278fef1e929857b60190e62683d39056da4032fce1a8b03c`.
The Phase 2 ARM roles built successfully with the gate closed. Their linked
ELF SHA-256 values are `e787dbca3f138c70e80a79915035cb2fbd3d557b5b9894cbf50f183d758b7ecf`
(Reset) and `2cab1c55f5a5d3c1d020113757eb75c74e7e5829199ce06f34216d2f21d882c8`
(Preserve). The UI capability query was verified in both compiled Lite objects.
All 49 X-T2 tests passed with the bounded commands above. Phase 2 test log
SHA-256 is `c8f74b12d102977a676d764c97da4c5ac22e89ad0f776e25cad4eee152749bf1`.
