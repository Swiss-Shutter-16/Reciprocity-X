# W35 M04: stock-owned save with settings unloaded, then recall (2026-12-27)

Verdict: **M04 is partial.** A stock-owned change made through the real I.Q. menu was saved to Custom 1 through the stock Back confirmation while FujiMod settings were unloaded, and both recall variants ran (settings unloaded, and a restart with a good card). The stage that **remains unrun** is a live card removal and reinsertion inside one guest session: the modeled card contacts never reach the guest and the only trigger found (the inferred CARD control line) powers the guest off, see the W33 card note. "Reinsert" is modeled here as a restart on a good card plus the saved NOR image. Everything below is **native emulation** (strict W8/W18/W31/W33 harness, SD loader route) of the frozen Reset ZIP, plus **static observation** of the stock image as loaded in the guest where stated. No physical-camera evidence. Artifacts are **offline, nondeployable**.

## Inputs

- Base `origin/main` f1a18c5 (merged forward to a532b10 before the final push), branch `codex/xt2-w35-m04`.
- Frozen Reset ZIP SHA-256 `f30bcee4fdf72e894675a39a13569e0eef766bdd7c2e87f84201c13dbbba2321` (rebuild result). Driver: the W33 `m33-run.py` (SHA `9c9471ef57fd963b545046753d69926ecbb7c33a3f795deda50225b42f20cd75`) spliced by `w35-m04-harness/splice.py` with `film_edit.txt` and `recall_pre.txt`. The recall runs used `w35j-run.py` SHA `2309e20f3b392e96e66e7ff130ca03dd51b44f7f211864a456bc9b3663330584`; the save run (`film-L`) used `w35i-run.py` SHA `f13fcf12e3fa36baaff47c168482ba434a05737f2f56f0cbd95eb01c4365d3d6`, which differs only by the recall hunk. The driver embeds the private ZIP and stays in scratch. `run.sh` is the W31 script with the archive path pointed at the WSL copy (SHA `d195a39d1b960c875f443dabc75e6cd320c2130bcd5113a632d82650f24bfc19`; W31 original `4833fe00...`).
- Carry (first-bank C1 save, W31): `saved.sparse` `74496dc212d5b2a583b41bc99f27f674340c1bde097a9746849b8329e338e38a`, `saved.nor` `909e1e56a09a632d55dfa9b237c49c0720524a0e4a0971b739f8da5ca352f5b7`.
- Authored fixture, as W33 (explicit): the carried card's `SETTINGS.JSN` sector (LBA 24960) overwritten in bytes 60 to 186 with `#`, file still 187 bytes (`c74bfed6...2c8c` to `a7d05cfd...2aa4`). The guest then reads `registered 2`, document `valid 0`, `load_error -116`: settings unloaded.

## Static finding: what makes the stock editor offer the save

Static reading of the live guest image (code read from guest memory by the driver into ignored scratch; no disassembly committed):

- Back in the C1 editor runs the stock handler at `0x1474fb8`. It calls `0x1474fe4`, which the Reset build redirects to `dj_bank_editor_dirty` (`0x2fa37c0`, source `tools/xt2_dj/custom_bank.inc`). That function calls the stock dirty check at `0x154414c` first and returns its result when nonzero, so an extension-only difference is consulted only when stock reports clean.
- `0x154414c` reads the current custom slot index (property `0x27`) and calls `0x1543f6c(7, 0, slot, 0)`. That function walks 12 stock properties in order (`0x208, 0x1fc, 0x1fd, 0x1fe, 0x1cf, 0x1d0, 0x213, 0x2a, 0x214, 0x215, 0x216, 0x1d1`, then `0x24c` through a second comparer `0xb511c0`), comparing each between context 7 and the slot's context through the property getter `0xbeb9a8`, and returns 1 at the first difference. Context 7 is filled by the stage step below (`0x1543e4c`, command `0x1b`), which changed 137 bytes in a snapshot area starting at `0x1191630` in the RAM diff.
- Consequence: the confirmation appears only when a **stock-compared property** differs from the stored C1 record after the stage press. W33's attempts changed fields that are not in that list (extension Highlight, Q Color/Sharpness observation words, a raw RAM write of the WB-mode byte, an equal-value rebind) or did not wait long enough after the stage press (below).
- Not established: the property name behind `0x1fc`, the first property that differed in the run. `0x208` compared equal and `0x1fc` differed (calls `0xb511a0(520, 7, 0)` then `0xb511a0(508, 7, 0)`, then the return at `0x1544144`).

## The save (case S): Film Simulation through the stock menu, settings unloaded

Strict replay, phase `m33unl-film`, `CORRUPT_SETTINGS=1`, carry as above, run `film-L` (log SHA `4940bafc0c23f9f059145b6b5911944d618cef1da94688ef9ecd41ac11841141`):

1. Cold boot reaches REC with 54 recipes; `SETTINGS.JSN` readback SHA `4511d966953f83d55b5abd4cc3978db036723049f9fc07c7e77a77b80f96885d` (unparseable), settings `-116`, stock C1 record SHA `a50c66e485dcb400df22866fb3d6cc822356cc55a182a5e1505ac0f0bf524857`.
2. Real menu path (modeled buttons): with the harness's earlier navigation leaving the Custom list open, Back to the I.Q. list, Up 14 to FILM SIMULATION (PROVIA), MENU opens the picker, Down moves to Velvia/VIVID, MENU commits. The list then shows `Velvia`. RAM diff of the 80 KiB stock block before and after shows the value 0 to 3 at five stock bytes (`0x11923e7`, `0x119299b`, `0x11940bf`, `0x119f2cb`, `0x119f84f`; the film-simulation identity of these is inferred from the picker, not decoded) and no change in the C1 record at `0x11937c0`.
3. Down 14, MENU (Custom list), MENU (Custom 1 editor), MENU on SAVE CURRENT SETTINGS (stage; hits `0x1543e4c`), wait **3** settle steps (270 million instructions), Back.
4. Back hit `0x1474fb8`, `0x1474fe4`, `0x154414c`, `0x1543f6c`; the return at `0x1474fe8` carried 1; REC menu state word `0x1c2c4ae` became 10 (the stock SAVE CUSTOM SETTING question). Up, step, MENU accepted: dispatch `0x5d`, stock copy `0x1543e20`, `0x2fa844c(8, 0, 0)`.
5. Result: stock C1 record SHA `a50c66e4...4857` to **`36355672d1f8888d5b4f976d2120b0e8cd013aae065d3dfc507d8c9032d981f6`**; exported NOR `fe6f74af7b40a906219e39d14bafa95caac1fcdc22bc089074f02b755ea72c76` (was `909e1e56...f5b7`); the corrupt SD file and extension rows stayed unchanged (`4511d966...885d`, rows all `[0, 0]`, `last_error -116`): the stock save worked while the extension write could not.

Controls and failed variants (all same fixture; logs in the table below):

- Same flow with the stage press followed by only **2** settle steps (`film-H`): the film change committed, but Back returned to the list with `confirm_key 0` and no stock record change. That run did not watch `0x1474fb8`, so whether the compare was reached is **unknown**; the only recorded difference from `film-L` is the settle count and the added watch PCs, so the timing sensitivity is an observation, not a proven cause.
- `film-I`: Back unstaged then staged after reopening, `confirm_key 0` both times.
- Editor-row route (`film-C`, `film-D`): the Film Simulation row in the C1 editor did not open its picker on MENU or Right within three settle steps; no change.
- `film-E`, `film-F`: navigation probes (back out of the menu, then Up from the Edit/Save row); they produced the I.Q. row map used above and no save.
- `film-A`, `film-A2`, `film-B`: earlier interrupted runs of the previous worker (log SHA `f6dc17b4...` ends at boot; `film-B` empty). Not evidence.

## Recall cases

Phase `m33recall`; the harness challenges live WB to -8/+8, then Select Custom Setting C1 (stock recall, copy event `[0, 8, 0]` seen in every row). Carry `carryL` = the good W31 card (`74496dc2...`) plus the NOR from `film-L`. Stock film byte at boot is PROVIA (0); recall must restore Velvia from the changed record.

| Case | Status | Result | Evidence |
| --- | --- | --- | --- |
| Save C1, settings unloaded, stock-owned change (S) | **run** | See above. | `film-L` |
| Mismatch A: recall, settings unloaded, changed record | **run** | Live film byte 0 to 3 (Velvia restored by stock); extension values all neutral; WB stays at the challenge -8/+8; SD row not consulted (`-116`). | `recall-A-changed`, log `8ea190b7ca10b90d25ef1a8aa560867a4a79d7a57e6f7866d44490b010f419b1` |
| Mismatch B: restart on the good card, recall, changed record | **run** | Settings load (`registered 2`, `valid 1`, `applied 1`). SD row `b1` digest `247062863` (old) vs record digest `393518698`, so the row is not bound: film byte 0 to 3, extension values neutral, WB at the challenge, SD settings file unchanged (`9190b017...b3a`, no rebinding on mismatch). | `recall-B-changed`, log `12575bfedd40cae0c829573f7c18e779cd4eeb73e1b6eff62112ef26d210159f` |
| Rebinding save with settings loaded (changed-value pair, loaded half) | **run (discovery)** | Phase `ubsave-equal` on `carryL`, extension fixture values, stock confirm accepted. The live stock settings at boot are PROVIA, so the stock copy wrote the C1 record back to `a50c66e4...4857` (digest `247062863`) and the SD row rebound to it; `settings.jsn` `c924e5c9e62478deeb1ded72bbdb34ec00add2dd73dae25bc5cf19dddf887541`, NOR `341a655d3e36778239fba5e7e4c9084336874f030d9922c76b57757d1abdedec`, SD `49ee5faadd66d973e329a8ce79378e8d66abacd4523a79de8272f1390aac55b8`. This phase includes a W31 RAM write that increments an unrelated word (`0x31306e8`, see W33 Finding 1), recorded as explicit. | `rebind-loaded`, log `dd857d6e4e40f8c7f70fa62c7201a009d032f523504a08a34fa5e6bef9231867` |
| Equal B: restart, recall with the rebound row | **run** | Digest match: extension values restored (clarity -4, grain 2/1/1, Color Chrome 2/1, tone balance -2, roll-off 2), WB mirror `[0, 0, ...]`. | `recall-B-rebound`, log `bfa13415a95299c5ebb5fb9bb33391ba166237e092f42f0236e6d89ffd039798`, carry `carryR` (SD `49ee5faa...`, NOR `341a655d...`) |
| Equal A (settings unloaded, record unchanged) and the loaded unchanged-record control | **run by W33, not rerun** | Stock-only values with settings unloaded; full restore on the loaded baseline. | W33 `m33-A-equal`, `m33-B-*` (W33 note) |
| Mismatch recall with FujiMod values restored after a loaded re-save over a changed record in a single guest session | **unrun** | Would need a live card removal inside one session. | blocker below |
| Live card removal, then reinsert in one session (stock removal path) | **unrun** | Contacts do not reach the guest; the CARD line (GPIO bank 10 pin 4, inferred) powers off the guest about 100 million instructions after the edge. | W33 Finding 2 |

## Remaining stage

Exact missing stage: **a modeled card-detect input that the stock guest samples and that does not trigger the power-off path** (or a reviewed authored substitute for it), so that a removal and reinsertion occurs in one running session between the save and the recall. All other stages above ran in strict replay. The unloaded-settings state itself is an authored fixture, not a real removal.

## Logs, hashes

| Run | Log SHA-256 |
| --- | --- |
| film-C (editor row, MENU) | `013227b9d8e0e54c1a6ae77800b10a37a9e3fab8b0be34ea93b0c8c10ca39020` |
| film-D (editor row, Right) | `a1e1db9e827f653829e0384c0bafa72b56d792a55efd85c7139609a973ac876f` |
| film-E | `c67558788ab2082e6653a1c7667b6804ff8a8337d763c2b518c716d36d5d817d` |
| film-F (I.Q. row map) | `010f38ec5a443e3b9f0880714e2ce935fe8f9f277a556a952d8b5490738bc94d` |
| film-H (change committed, no confirm) | `2ca3b28a751eda512dae545af83368a5e0e1c82a01e1086a57bdb103abf96229` |
| film-I (unstaged and staged Back) | `0f1c78ceccec6b14a677c63f71d46c282d3d1ca6085d1acfe96919896a9504ea` |
| film-J (RAM dumps) | `608fb87b88a4011bb8ac51f5abed114bb01839c6f40f8dc49c9148ecc420a837` |
| film-K (code dump) | `bf24c1e254cfb8157ba6f723b7b4c408d1df393e16459c5b24e7795f4b3b6e31` |
| **film-L (save)** | `4940bafc0c23f9f059145b6b5911944d618cef1da94688ef9ecd41ac11841141` |
| recall-A-changed | `8ea190b7ca10b90d25ef1a8aa560867a4a79d7a57e6f7866d44490b010f419b1` |
| recall-B-changed | `12575bfedd40cae0c829573f7c18e779cd4eeb73e1b6eff62112ef26d210159f` |
| rebind-loaded | `dd857d6e4e40f8c7f70fa62c7201a009d032f523504a08a34fa5e6bef9231867` |
| recall-B-rebound | `bfa13415a95299c5ebb5fb9bb33391ba166237e092f42f0236e6d89ffd039798` |

`film-G` was killed by my own shell timeout before finishing (no result). The RAM and code dumps came from the guest and stay in ignored scratch.

## Reproduce (WSL scratch, one replay at a time, keep a foreground `wsl.exe` attached)

```bash
python3 splice.py ~/w31/replay/m33-run.py w35j-run.py          # uses film_edit.txt and recall_pre.txt
CORRUPT_SETTINGS=1 RUN_SCRIPT=w35j-run.py bash run.sh m33unl-film film-L carry
bash mkcarry35.sh film-L carry/saved.sparse carryL               # good original SD plus film-L's saved NOR
CORRUPT_SETTINGS=1 RUN_SCRIPT=w35j-run.py bash run.sh m33recall recall-A-changed carryL
RUN_SCRIPT=w35j-run.py bash run.sh m33recall recall-B-changed carryL
RUN_SCRIPT=w35j-run.py bash run.sh ubsave-equal rebind-loaded carryL
bash mkcarry35.sh rebind-loaded rebind-loaded/retained/saved.sparse carryR   # run's exported SD plus its NOR
RUN_SCRIPT=w35j-run.py bash run.sh m33recall recall-B-rebound carryR
```

`mkcarry35.sh` takes the SD image as an explicit path (it previously chose by run name; fixed after review). The documented carries were built by hand with the intended pairings and the hashes agree: `carryR` is `rebind-loaded/retained` SD `49ee5faa...` plus NOR `341a655d...` (the hashes in the recall-B-rebound row); `carryL` is the original good SD `74496dc2...` plus the `film-L` NOR `fe6f74af...`.

## Hand-off for `detail.inc` and the writer

Nothing was edited in `detail.inc` or the settings writer. Observation for their owner: with settings unloaded the stock path alone saves a stock-only change (this note), so the W33 expectation holds once a stock-compared field differs. The extension row is not rebound by that save (the SD file stays stale), which is the intended mismatch behaviour; a loaded re-save rebinds it.

## Ledger

M04 is moved to `partial` through the generator overlay (`tools/xt2_dj/function_ledger.py`), citing the section below.

### M04 bank save with settings unloaded

(This heading is the ledger citation anchor.)

Stock Film Simulation change through the I.Q. menu was saved to C1 through the stock confirmation with settings unloaded (authored corrupt-settings fixture), then recalled with settings unloaded and after a restart on a good card; mismatched digests restore stock values only and leave the SD row stale, a loaded re-save rebinds it and a later recall restores the extension values. Live card removal and reinsertion inside one session is not modeled and stays unrun.
