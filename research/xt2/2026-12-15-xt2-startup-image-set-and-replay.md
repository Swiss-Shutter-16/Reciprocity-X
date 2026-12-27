# XT2-BOOT-3 — the real 4.41 startup image set, and how far it runs on a bare core

Date: 2026-12-15 · Seat: Claude Cloud (supplementary engineering) · Issue: #48 · Task: XT2-BOOT-3

Supersedes section 5, items 1 and 2, of
2026-12-15-xt2-minimal-component-loading.md
(XT2-BOOT-1), which recorded the original update file and the pinned toolchain as absent. Both are
reachable from this environment; the update file has now been obtained and hash-verified. The
remaining blockers in that section are unchanged and restated below.

Nothing here touched a camera, and nothing here is a hardware-verified result.

## 1. Inputs, by identity

| Input | Identity | Where it is kept |
| --- | --- | --- |
| X-T2 firmware 4.41 update file | `FWUP0010.DAT`, 53,543,964 bytes, SHA-256 `dd02ec5a862cf0e6f03a519a600ed99435efa442848249945b13ca6d78fabb25`, from `https://dl.fujifilm-x.com/support/firmware/x-t2-441-c11o28bm/FWUP0010.DAT` | local scratch only; not committed |
| Public startup map | `fujimod/catalog/firmware/xt2/4.41/application-startup.generated.json` in `justjake/fujimod` at `83bb91438ca8bb0fda9d0bfdfa90e15ac0911494` (GPL-2.0), 5,452 bytes, SHA-256 `ad482f68bfbc164040926b1d3c033c4765744e9455d55754ba3fe765035282c1` | read in place; not copied into this repository |
| Decoder | `tools/xt2_fw/fflz.py`, this project's own FFLZ implementation (#471, #472) | this repository |
| Emulator | Unicorn 2.1.4, `UC_CPU_ARM_CORTEX_A7` (`requirements-emulation.txt`) | pinned |

The map declares the firmware digest the downloaded file has, so the two inputs are of one
firmware version. The map's own provenance is upstream's; this note does not establish it.

Both tools **refuse to run at all** unless the supplied file's whole-file SHA-256 equals the map's
`firmware_sha256`, and each report names that digest, so a result is always tied to one exact
original: a byte changed anywhere outside the declared flash span would otherwise still have
extracted as a clean set (independent review of #484). `--out-dir` is likewise refused if it lies
inside a Git worktree, so decoded firmware cannot be written into a repository by mistake.

## 2. The update file stores the payload inverted (SO)

In the 4.41 update file the firmware payload is the **one's complement** of the firmware bytes:
every byte must be inverted before an image is sliced or a packed unit decoded. Without the
inversion the declared flash span, every raw image and both packed units all mismatch, and the
packed units present header words such as `0xffba0ca3` that no decoder can accept. With it, the
map's own flash digest (`52a850cb…`, 53,543,360 bytes at offset 604) reproduces exactly.

`tools/xt2_fw/startup_image_set.py --transform auto` chooses the transform that reproduces the
declared flash digest and records which one it used, so a future firmware that is not inverted
needs no code change and no silent assumption.

## 3. All nine startup images verify, both packed units through our own decoder (SO)

```
python -B -m tools.xt2_fw.startup_image_set \
  --startup-map <map> --update-file <FWUP0010.DAT> --out-dir <scratch>
```

Result: `match 9`, `size_mismatch 0`, `hash_mismatch 0`, `decode_failed 0`,
`payload_transform "invert"`, map `xt2-441-application-startup`,
`update_file_sha256 dd02ec5a…fabb25` — the identity check above, so the nine matches below belong to
that exact original and no other file.

| Load address | Encoding | Bytes | Status |
| --- | --- | --- | --- |
| `0x40000` | raw | 113,408 | match |
| `0x1e0000` | raw | 4,313,740 | match |
| `0x6f0000` | raw | 590,640 | match |
| `0x950000` | raw | 1,024 | match |
| `0x950400` | raw | 243,456 | match |
| `0xa50400` | raw | 243,456 | match |
| `0xb51000` | **method4** | 4,584,284 | match |
| `0x13d4000` | **method4** | 7,168,000 | match |
| `0x24b7000` | raw | 8,007,680 | match |

The two `method4` units are 4.58 MB and 7.17 MB of genuine firmware decoded by
`tools/xt2_fw/fflz.py` to a byte-exact digest match. This is the first full-map parity against
real X-T2 firmware; CDXQ-4 recorded it as unverified, and the authored vectors of #471/#472
exercised the format but not this volume of real data. It is still byte equality against one
public map, not execution and not camera acceptance.

## 4. How far the stock startup runs on a bare core (SO, with MODEL substitutions)

`tools/xt2_fw/startup_replay.py` loads the verified images at their declared addresses, writes the
map's `loader_handoff` block at `0x900000`, sets the map's initial state (`Pc 0x57980`,
`Pstate 0xd3`, `R0 0xcf80e0`, `R1 0x900000`) and runs a bounded count of instructions. No board is
modelled: no second core, no interrupt, no timer, no peripheral behaviour. Accesses outside the
RAM window are satisfied with zeroed memory and recorded — a MODEL substitution, not an
observation.

Stage reached, at a 1,000,000-instruction bound:

- **335,303 instructions** of stock code execute before the first access outside RAM: a 4-byte
  write of `0x80000000` to `0xffff1184`, from `pc 0x5ab54`. That is the only substituted window in
  the whole run (`0xfff00000`).
- Execution then settles in a four-instruction cycle, `0x41f6c`–`0x41f78`, over 3,234 distinct
  instruction addresses visited in total:

  ```
  0x41f6c  str r0, [r2]      ; r0 = 1, r2 = 0x5bfe4   — raise the request
  0x41f70  ldr r1, [r3, #4]  ; r3 = 0x5bf38, so [0x5bf3c]
  0x41f74  cmp r1, #0
  0x41f78  bne 0x41f6c                                 — spin until it is cleared
  ```

  The polled word `0x5bf3c` sits above the top of the image at `0x40000` (which ends at
  `0x5bb00`), so it is a RAM variable another agent is expected to clear. INT: this is the
  **dual-core startup handshake** — the map declares `cores: 2`, and the immediately preceding
  write of `0x80000000` to `0xffff1184` is consistent with releasing the second core. A
  single-core replay has nothing that can answer it.

- Supplying exactly one modelled ack (`--ack 0x5bf3c=0@0x41f74:2000`) releases it at instruction
  533,592, confirming the flag is the only thing holding that stage. Execution then continues for
  the full 20,000,000-instruction bound over 4,231 distinct addresses without settling into a short
  cycle, cycling instead through a 46-address region around `0x5ab94`. Every ack is listed in the
  report as `"source": "harness (MODEL)"`, so harness-supplied progress cannot be read as firmware
  progress.

This says where a bare core stops. It does not say the camera boots, that any stage completed
correctly, or that a component would be reached. Upstream's own X-T2 emulator reaches `rec_ready`
with a modelled board whose inputs were borrowed from an X-T20 and are labelled there as not
measured on an X-T2 (`research/xt2-441/emulator.md`, UP).

## 5. Where our component would sit (SO)

The qualified card region of the `xt2-441` mod target, `0x2e70000 + 0x90000` (executable), does
not overlap any startup image: the topmost image ends at `0x2c5a000`, leaving `0x216000` of space
below the region, and the loader handoff block (`0x900000`–`0x9005c0`) is far below it. So the
placement XT2-BOOT-2 demonstrated is consistent with the real 4.41 memory map. Nothing in the
stock startup was made to jump there; that remains the open question.

## 6. Dependency status, corrected

| Dependency | Status now | Evidence |
| --- | --- | --- |
| Original 4.41 update file | **obtained and verified** (size and SHA-256 as recorded) | section 1 |
| Arm GNU Toolchain 13.2.Rel1 | **reachable**, not installed: `developer.arm.com` answers and redirects the 13.2.Rel1 arm-none-eabi archive to `armkeil.blob.core.windows.net`. Our component currently builds with clang/lld, so a byte comparison against the pinned gcc build is open | section 1, XT2-BOOT-1 §4 |
| A delivery mechanism of our own | **still missing.** Upstream delivers a mod as `ffboot.bin` at the card root; we have neither the packaging nor the loader facts to make the stock startup enter our region | XT2-BOOT-1 §2–3 |
| Licence and provenance decision on upstream's mod runtime | **still the gate.** Facts may be described; code, headers, symbol tables and data files may not be reused until the owner or the Coordinator decides | AGENTS.md, XT2-BOOT-1 §5(3) |
| A board model good enough to carry the startup to the point a component is reached | **still missing.** The next concrete piece is the second core (or a model of it) — see section 4 | section 4 |

## 7. Smallest next actions

1. Install the pinned Arm GNU 13.2.Rel1, rebuild the minimal component with `arm-none-eabi-gcc`
   and record whether the artifact is byte-identical to the clang build.
2. Model the second core as a real executing agent rather than an ack: run a second Unicorn
   instance from whatever entry the `0xffff1184` write establishes, and report the stage both
   cores reach together.
3. Ask the Coordinator for the licence and provenance decision on upstream's mod runtime; without
   it the delivery half cannot start, whatever the emulator shows.

## 8. Reproducing

```
python -B -m tools.xt2_fw.startup_image_set --startup-map <map> --update-file <dat> --out-dir <scratch>
python -B -m tools.xt2_fw.startup_replay   --startup-map <map> --update-file <dat> --instruction-limit 1000000
python -B -m tools.xt2_fw.startup_replay   --startup-map <map> --update-file <dat> \
       --instruction-limit 20000000 --ack 0x5bf3c=0@0x41f74:2000
python -B -m pytest -q tests/test_xt2_startup_image_set.py tests/test_xt2_startup_replay.py
```

The update file and decoded images stay in local scratch: no firmware byte is committed, and the
public map is read in place rather than copied. Neither tool reaches the network or a device.
