# W47d: public X-T2 4.41 SD-start project (henrikx/fujifilm-x-t2-cfw) against our evidence

Status: offline desk study plus read-only static checks, nondeployable. Branch `claude/xt2-w47d-henrikx-cfw-study`, base `8241c52`, coordination #811. No camera operation, no firmware or upstream binary committed, no upstream code copied, nothing built or run in an emulator. One edit outside this note: a "never with this card" row in `autoboot-session-results-form.md`.

## Source and terms

| Item | Value |
| --- | --- |
| Repo | `henrikx/fujifilm-x-t2-cfw` ("UltraTrack"), public, read with `gh api repos/henrikx/fujifilm-x-t2-cfw/contents/<path>` only; never cloned |
| Commit read | `157350b0a46f54a998c7ec9fba98194c969e12f2` (latest at read time, 2026-12-27T16:06:34Z; five commits that day, first `ad4fc99384`) |
| Licence | MIT (`LICENSE`; GitHub reports MIT). `emulator/patches/` is GPL-2.0 and stays separate. Firmware is not in the repo; the user supplies `FWUP0010.DAT` |
| Paths cited | `README.md`, `docs/card-test.md`, `docs/port.md`, `docs/stored-data.md`, `docs/room.md`, `docs/testing.md`, `card/starter.S`, `card/make.py`, `store/try_store.py` (all at the commit above) |
| Use here | Facts and addresses only. Any later code import needs the MIT copyright and licence notice kept and a reviewed provenance entry; do not mix in the GPL-2 patches |

Evidence classes. Upstream tags: **[HW]** reported by the author as run on one real X-T2 4.41 (a self-report; unverified by us), **[E]** author's emulator run (openfugaku-tools emulator pinned by them at `4295e16b003abc900b50e328d5daedc26a1e93be`), **[U]** Unicorn, **[R]** read in code, **[A]** assumed. **[V]** below means **we reproduced it by static reading of our own pinned 4.41 DAT this session** (`FWUP0010.DAT` SHA-256 `dd02ec5a862cf0e6f03a519a600ed99435efa442848249945b13ca6d78fabb25`, read only in WSL; no byte copied into the repo). A claim of one class never proves the next.

## 1. SD start: mechanism and chord

| Fact | Upstream (class) | Against ours |
| --- | --- | --- |
| Chord | Hold in the **rear** command dial and **Fn1**, switch on, hold about 2 s. Front dial with Fn1 started normally on their camera [HW]. They credit the rear dial to openfugaku and an X-E3 project, the front dial to xt2-fx-secondary-menu | Matches the owner chord now in our session form (Fn1 plus rear dial). Our form says hold about 20 s; theirs about 2 s because their file is 200 KB (ours loads a large image). Not a contradiction, but the hold time is image-size dependent |
| Card | Slot 1, FAT, 32 GB or less [HW says "32 GB or less"]. ROM model [R, E]: missing file or exFAT: power off, no fall back to flash; no card: dark; ROM loads both files with no content check | Add to our session card (done). Our earlier card format was not recorded in the repo; the form now requires FAT 32 GB or less |
| Files | `ffboot.bin` 200,704 bytes (0x31000) and `ffsys.bin` 2,048 bytes, plus `SHA256SUMS`; no FFAUTO. A start needs the chord every time | Same names as our FFBOOT/FFSYS. They have no FFAUTO; our FFAUTO route is the separate NOR stub (W49), a later gate |
| FFSYS | Logical flash bytes `0x210..0xa0f` (DAT offset `0x46c`, bytes inverted) | **[V]** SHA-256 `b1e52216d083b43b430b2abcb880ebf72ca055c0ff9623d23bc03bddcb539351`, identical to our FFSYS hash. **Wording correction for W43:** our flash-map row says FFSYS is the source at NOR `0x0`, span `0x800`; the source is the 2,048 bytes at logical `0x210..0xa0f`, which runs past `0x800` |
| FFBOOT | The stock loader, logical flash `0x20000..0x2ffff` (0x10000 bytes), zero padded to 0x31000, word-sum in the last word, plus 0x200 bytes of own code at `0x24000`. The ROM loads it to RAM 0 and runs it; the stock loader then loads the stock firmware from NOR | Different build route from ours (public recipe: a 46,505,984-byte full RAM image). A small loader-only FFBOOT is a second, lighter option that keeps NOR firmware stock. **[V]** loader words: `0x20` holds `0x100`; `0xf0..0xff` four zero words; word at `0xf0+0x10` is `bl 0x180` (`0xeb00001e`) at `0x100`; `0x69c` is `mov r6,r0` (`0xe1a06000`) in logical `0x20000..` |
| Patch points | Reset vector `0x20` -> `0xf0` (starter); `0x69c` (after loader unpack, before firmware) -> main-part sum check and one hook at `0xce515c`; text edit at `0x64fbd4` | **[V]** `0xce515c` is `0xe8bd8830` (pop {r4,r5,fp,pc}) in the unpacked main unit 5 at RAM `0xb51000` (packed at flash `0x230000`, 0x45f35c bytes). Matches our unit map |
| Second core | The loader expects the ROM to hold core 1; their starter parks core 1 until loader word `0xe974` is 0, else a settings reset in flash occurs (11 of 24 early-release moments failed in their emulator) [E, T] | Matches our startup note (two cores, Cortex-A7, cloned second-core start is an emulator model). Useful as a failure mode: early core 1 can reset flash settings. Not reproduced by us |
| Safety checks | whole-file sum, main-part sum over 4.5 MB (fits 4.41 only), 16-byte text compare; mismatch stops dark or does nothing | Compare with our `autoboot_card.py` verifier (length and CRC32). They also hard-pin version 4.41 in the start |
| Proven on a camera | README: both builds work on one X-T2 4.41. `card-test.md` (older) says AF TEST appeared on one X-T2 with settings unchanged [HW]; the same page says power-off and sleep are not shown [E], while README says the unlocked build kept settings after power-off on 27 Dec [HW]. Their docs disagree internally, so the power-off claim is recent and self-reported | First public evidence for our exact camera and firmware. Treat as unverified until our own session |

Memory facts reusable for our payload placement (all upstream [R]/[E], not checked by us): free code space `0x21100..0x31000` in a 0x31000 file, `0x31000..0x40000` possible with a longer file but the author never ran a longer file on a camera; working memory `0x170000..0x1e0000`. A file longer than 0x31000 is therefore untried on hardware by them.

## 2. The write lock and the four functions

Upstream claim (README, `port.md`): the first word of four functions is replaced by `mov r0,#0; bx lr` ("nothing done, success") before the firmware starts; undone together with all other patches if a later load check fails [E, R].

| Function | Upstream role | **[V]** here |
| --- | --- | --- |
| `0xce3da4` | stored-data write (refuses blocks below `0x332`) | Real function prologue (`push {r4-r7,fp,lr}` form). The 0x332 refusal was **not** reproduced (no match in the first 60 words); unverified |
| `0xce3f28` | stored-data erase | Real prologue. Same caveat |
| `0xce3d40` | firmware-block write | Real prologue. Called from `0xce4218`, `0xce4560`, `0xce5fd4`. Matches W43 (`0xce3d40`) |
| `0xce457c` | firmware-block erase | Real prologue. Called from `0xce5f90` and, in unit 6, `0x15cc1ec`, `0x15cc230`, `0x15e7000`..`0x15e70a0`. Matches W43 (`0xce457c`, dispatcher `0x015e6e20`) |
| `0xc5a63c` / `0xc5aedc` | low-level flash program / erase | **[V]** low-level program is reached by direct BL only from `0xce3d8c` and `0xce3df4`; erase only from `0xce3f64` and `0xce45b8`. These are inside the four wrappers. Matches W43's `0x00c5a63c` and agrees with upstream's "only two functions send the commands" for direct calls |
| `0xce92fc` | full settings reset | Real prologue; called from `0xce9584`, `0xceb6d8` and unit 6 `0x14d9098`, `0x15d1638`, `0x15d54xx`, `0x16f3c64`, `0x16f9360` |

Limits that matter for us:
- A static direct-call scan finds nothing else that calls the low-level pair; it says nothing about function pointers, computed addresses or the loader's own driver (upstream also lists these as unseen, and says the loader has a driver of its own with no write seen [E]).
- The lock makes **everything saved vanish at restart**, including settings, C1-C7, counters and error log. It cannot coexist with W42 NOR-resident storage unless our storage writes through its own path, which the lock would not block (and which would then be the one unreviewed writer). Decide that explicitly: a "locked first session" and a "NOR storage session" are different packages.
- Not covered by the lock, per upstream: the power chip (date, 16-byte settings head).
- The lock was checked in their emulator only, by flash comparison, not on a camera [E].
- Offline-use value for us: a lock could reduce the chance of a flash write in a first-run session. It is a **proposed mitigation with unverified hardware coverage**: a successful start or a power-off message does not prove no flash write occurred (indirect calls, computed addresses and the loader's own driver are unverified, and upstream's only flash comparison is from its emulator). It must not be used as a no-write proof to accept a camera session; any such session still needs the owner's per-operation approval and our own review.

## 3. Flash map: comparison with W43 (#818)

Upstream reads the stock table at `0xf7ecc4` (64 KB blocks) and assigns owners; W43 reads the same 27-row table and left owners unknown. Upstream owner assignments are **hypotheses from reading code and an emulator**, not our result.

| NOR range | W43 (#818) | Upstream (class) | Status |
| --- | --- | --- | --- |
| `0x000c0000..` (`0x4a000`) | default parameter window | "default adjustments" [R] | agrees |
| `0x03320000..0x3820000` | body data, owners unresolved, calibration lead at `0x0334c000` | correction data of up to 20 lenses, 4 blocks each, written at lens registration `0xc8ee98` [R, I]; openfugaku calls it calibration | new candidate owner; disagreement on name only |
| `0x03820000` (0x20000) | owner unknown | list of those lenses, mark `0xabc123f9` [R] | new candidate |
| `0x03840000..0x3d60000` | "configuration area", first `0x4a000` observed as **a redundant copy** of the parameter window; identity field per other upstream | **factory adjustments, unique, 2 MB used (`..0x3a3ffff`), mark `0xaa55` at +0x202, one copy, not equal to defaults**; `+0xc0000` probably the bad-pixel map [I] | **Contradiction** with `native250-nor-resident-state-design.md` ("redundant copy"). Resolve conservatively: treat `0x3840000..0x3d5ffff` as unique per body and never written (our flash-map note and W42 already exclude it). Per upstream not equal to the default window |
| `0x03d60000..` | owners unknown, class 4 | error log, 16-byte entries, two halves | new candidate |
| `0x03da0000..` | owners unknown | counters, first-use date, shutter count, two halves, sum | new candidate |
| `0x03de0000..0x3e20000` | stock main settings journal type 2 | main settings, 0x1000 bytes, two halves, repairs one bit, written at power-off, standby or reset, only if a byte differs | agrees; adds write triggers |
| `0x03e20000..0x3e60000` | stock custom-bank journal type 3 | C1-C7 and names, **written immediately** on change | agrees; adds trigger. Matches W35/W10 appends |
| `0x03e60000` (0x80000) | owner unknown | hang log if enabled | new candidate |
| `0x03ee0000` | owner unknown | last GPS position | new candidate |
| `0x03f20000..` | owners unknown | Wi-Fi and PC names and keys | new candidate |
| `0x03f60000..0x4000000` | owner unknown | "nobody found" | agrees: unknown |

Other disagreement: upstream says the **update** rewrites all 2 MB of the adjustments (via `0x15cd358`) and probably pixel mapping does too (`0x1677498`); W43 and W46 show the stock update requests ending at `0x03320000`. **[V]** `0x15cd358` makes only four direct calls in its first 120 words (`0xce35c4`, `0xcf2bbc`, `0xce38b0`, and `0xcf2bbc` again), none to the four write/erase functions, so upstream's claim is not reproduced and its mechanism is unidentified. Keep W43's footprint as the stronger statement for an update, flag upstream's as an open conflict, and keep both PIXEL MAPPING and updates off any session.

## 4. Unlocked build: how settings are stored

- It never writes flash itself. It places its bytes inside the **stock settings records**: nine bytes of C's AF mode at record `+0x7d4` (settings `+0x6e0`) and one choice byte at `+0xdf4` (settings `+0xd00`) [E]. The firmware's own power-off or standby writer saves them with the record's own sum. The in-RAM triple copy (in use `0x119287c`, confirmed `0x1193fa0`, undo `0xffd0a0`) carries them [R].
- Trigger: power-off, standby, reset, and only if a byte differs. C1-C7 are written at once on change. Auto power-off OFF plus **battery out instead of the switch** keeps a session from reaching flash [R]; matches the owner-reported battery behaviour we already carry.
- Power-cut behaviour [E, Unicorn tests]: records alternate halves, the half holding the newest is never erased, one bad bit is repaired, two bad bits fall back to the previous record, all records bad means a full reset including C1-C7. Not shown: real flash timing, a battery failing mid-write, a bad power-chip head.
- "Storing test" is `store/try_store.py` (commands `make`, `starts`, `damaged`, `shooting`); the commit `53e0464aa3` made the head check value a sum. With the joined card file the author ran it with no failed check [E].
- Fit with ours: this is the same stock journal our W42 design treats as "stock main settings journal" (W35/W10 saved-object layout, 4 KiB objects, footer XOR). Their record is `0x1000` bytes with stored fields, our `0x804..0xf7b` region is zero in observed pages but covered by stock field stores; they used only bytes already inside stock fields they redefined (`+0x7d4`, `+0xdf4`), without changing the record size or checks. That is a **third storage route** besides W42 NOR slots: ride the stock record. It needs the same ownership proof our design note demands before any reuse.

## 5. Emulator and tests we could reuse

- They run the whole camera in the **openfugaku-tools** emulator at `4295e16b…` with their own GPL-2 patches; we pin other commits (`fcb59f43…`, `ffb29ce4…`). Different pins, so results are not interchangeable.
- Reusable ideas (MIT, small): `card/try_card.py` modes `stock | card | idle | broken | other | watch | first | early` (the `early` sweep of second-core release moments is the one our strict replay lacks); `tests/test_card.py` (instruction-level starter, damaged files, 35 languages); `tests/rights.py` (the camera's own page table so unit tests fault where the camera faults); `store/kept.py` + `records.py` (keep flash and power-chip registers across a simulated power cycle); `docs/testing.md` pre-camera rules (read every firmware pointer, compare to 0, test with 0 and stale values; locked build first).
- Not ours: UltraTrack tracking code, simulator, scenes (CC0 downloads), roughly 2,200 files; irrelevant to Package B.
- Ghidra helpers `tools/ghidra/*.java`, `tools/unlz.py`, `tools/unpack.py`: MIT; we have our own verified readers; the unpack used here only reproduced the unit load addresses and sizes in W43's table, not its digests.

## 6. Claims by evidence class

| Claim | Class | Reproduced here |
| --- | --- | --- |
| Both locked and unlocked builds work on one X-T2 4.41; settings kept after power-off | upstream self-report [HW], newest and README only | no |
| AF TEST shown, settings unchanged, with `card/` alone | [HW] self-report (card-test) | no |
| Rear dial + Fn1 chord; front dial does not | [HW] self-report | consistent with owner chord |
| ROM loads both files unchecked; exFAT and missing file power off | [R] public ROM copy + [E] their model | no |
| Four functions and the flash controller callers | [R] | **yes, static, direct BL only** |
| Stored-data functions refuse blocks below `0x332` | [R] | no |
| Write lock leaves no flash write | [E] | no |
| Factory adjustments unique, `0xaa55` mark at +0x202 | [R] | no |
| Update rewrites 2 MB of adjustments (`0x15cd358`) | [R] | not reproduced |
| FFSYS offset `0x210`, hash b1e5… | [R] | **yes** |
| Loader patch words and hook word | [R] | **yes** |
| Power-cut safety of the settings store | [E], Unicorn | no |
| Real caches, timing, sleep, power-off from shooting view | not shown (upstream says so) | no |

## 7. Cautions for our session card and plans

Added to the session card (this PR): never with the card in: PIXEL MAPPING, firmware update, service mode, USB/Wi-Fi, movie, slot 2, C1-C7 changes; FAT card of at most 32 GB, slot 1.
Also recorded here:
- Frozen or dark camera: battery out, card out (same as our first line); do not leave a frozen camera with the shutter open towards the sun or unattended.
- Hold the chord until the screen renders; with the wrong keys the camera starts stock.
- Fujifilm service may be refused after changed firmware.
- Their unlocked build can store wrong settings if their code misbehaves; a "SHOOTING MENU RESET" usually recovers. A full reset also clears C1-C7.

## 8. Contradictions with our notes (for the leads)

1. `0x3840000`: our design note says redundant copy; upstream says unique factory data. Treat as unique.
2. W43 FFSYS source row: `0x0 / 0x800` should read logical `0x210..0xa0f`.
3. Update footprint: upstream says the update rewrites the adjustments; W43 request ranges do not reach them. Not resolved here.
4. Hold time: owner/our form says about 20 s; upstream about 2 s for a small image. Size dependent, still owner to confirm.
5. Upstream's small FFBOOT (0x31000, stock loader + hook) versus our 46 MB image route: both start from the same ROM and chord. If our package can ride the stock loader plus a memory patch, a short FFBOOT cuts the hold time and the exposure of the ROM load.

## Not shown

No upstream behaviour was run. Nothing here authorizes a camera operation, a flash, or the use of the upstream build.

## Reproduction

Upstream: `gh api repos/henrikx/fujifilm-x-t2-cfw/commits/HEAD --jq .sha`; `gh api repos/henrikx/fujifilm-x-t2-cfw/contents/docs/port.md --jq .content | base64 -d`; same for the other cited paths; `gh api repos/henrikx/fujifilm-x-t2-cfw --jq .license.spdx_id`.
[V]: in WSL, one scratch Python script (not committed) read `FWUP0010.DAT` (SHA-256 above), inverted bytes from offset `0x25c`, took logical `0x210..0xa0f` for the FFSYS hash, unpacked flash `0x230000` (RAM `0xb51000`, 0x45f35c bytes) and `0x440000` (RAM `0x13d4000`) with the 20-byte-header run/copy format, then printed function words and scanned for `BL` to the six targets. Output as quoted above; the unpacked images lived in `/tmp` only and were deleted.
