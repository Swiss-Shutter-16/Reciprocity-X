# X-T2 mode and slot setter replay

XT2-FILM-8/9. Native execution of isolated stock calls on authored RAM.
Use the same unit 5 and unit 6 identities and calling conventions as the
[reader](2026-12-16-native-profile-readers.md) and
film setter experiments.

Run `python3 -B -m tools.xt2_fw.profile_roundtrip DIRECTORY` with verified
decoded 4.41 files `0x00b51000.bin` and `0x013d4000.bin`. Unicorn 2.1.4
Cortex-A7 ARM, 256 instructions per call, fresh stack and registers.
JSON stdout SHA-256 including newline on Linux
`508664331949dda387f83275d07cf7fe0242e4ffdc64497125dadc4335c80a4e`.

| Unit 6 entry | Field | Observed conversion of unsigned byte n |
| --- | --- | --- |
| 0x157a6a8 | +0x67 | min(n, 8) |
| 0x157b0cc | +0x44 | 0–2 unchanged, otherwise 0 |
| 0x157b148 | +0xb0 | 1 only for 1, otherwise 0 |
| 0x157af50 | +0x8c | 0–6 → 0, 7–8 → 1, 9 → 2, 10–31 → n−6, 32 → 3, others → 5 |
| 0x157ac4c | +0x70 | 2–5 → n−1, otherwise 0 |

All 1,280 calls in the byte sweep wrote one byte at the expected offset.
The setter harness leaves prior contents intact until the guest writes.
A memory hook catches missing, duplicate or neighboring stores even if
the final bytes would match. The earlier readers retain their own output
sentinel in a separate scratch copy.

Static constructor sites 0x157b478 and 0x157b4f8 source record +0xa5 and
+6 for the same +0x70 and +0x8c mappers (0x157abf0 and 0x1579dfc).
0x157b5bc stores 1 at +0xf7. That flag is an authored input here.
The +0x67 standalone setter has no demonstrated constructor linkage.

## Reversible transitions

Start from bytes 0–255 repeated 16 times, set +0xf7 and apply saved raw
inputs in table order within each group. For every combination of distinct
setter outputs, apply one representative input tuple, compare the native
unit 5 result with the previous reader rules, replay the saved inputs and
compare all 4,096 bytes and the restored reader result. Counts below are
for changed-state trials, including any equal to the baseline.

| Reader | Saved raw inputs | +0xf7 | Results in numeric order starting at 0 | Baseline | Restored |
| --- | --- | --- | --- | --- | --- |
| Mode 0xd0eef4 | 255, 1, 1 | 1 | 6, 15, 21, 8, 4 | 2 | 54/54 |
| Slot 0xd0f0ac | 32, 3 | 0 | 0, 0, 0, 78, 26, 26 | 5 | 130/130 |
| Slot 0xd0f0ac | 32, 3 | 1 | 5, 5, 5, 69, 23, 23 | 1 | 130/130 |

Several raw inputs share an output. In particular feeding stored +0x8c
value 3 back as raw input would produce 0. Keep the original inputs for
restoration. No names, persistent recipe writes, full constructor behavior
or camera restoration are established. The X-T2 suite with LLVM 19.1.7
passed 349 tests and 96 subtests.

## XT2-FILM-10 and XT2-FILM-11 caller paths

Run `python3 -B -m tools.xt2_fw.profile_callers DIRECTORY/0x013d4000.bin`
with the same verified unit 6. JSON stdout SHA-256 including Linux newline
`dbad67d9481c7e3fda8527a269b149ab2dad9ffd419a6798198b625f17f733a1`.
22 tests passed with `python3 -B -m pytest -q tests/test_xt2_profile*.py`.

These five ARM slices include the helper, stack temporary and actual
setter call. They stop immediately after the setter. Each run requires
one matching non-stack write. The 4 KiB destination starts filled with
0x5a at 0x1c2e8fc. The slot callers load this address from literals.
The mode callers receive it in an authored register. SP and FP use
stack offsets 2048 and 2304 in an 0xff-filled page. The per-slice
budget is 256 instructions. No configuration getter was substituted.

| Start → exclusive stop | Input → destination | Stack temporary | Trials |
| --- | --- | --- | --- |
| 0x170c800 → 0x170c81c | R6 → R5 | FP−0x2c | 134 |
| 0x170ce24 → 0x170ce40 | R5 → R6 | FP−0x2c | 134 |
| 0x170f300 → 0x170f324 | R5 → R4 | FP−0x24 | 134 |
| 0x170cb6c → 0x170cb84 | R0 → R5 | FP−0x3a | 256 |
| 0x170d190 → 0x170d1a8 | R0 → R6 | FP−0x39 | 256 |

The first three sites use 0x170af2c → 0x1724048 and then 0x157a6a8.
0x172c674 indexes 0x19a0cf4 + 10 × input, byte +2. We sampled indices
0 through 66 because the helper explicitly compares against 0x42.
This does not establish the extent of that table. The 0x1c54531 byte
was 0 or 1, R7 was 0x1c53c00. The loaded global at 0x1dadf32 was
authored zero. Each site wrote 1, 3, 4, 5 and 7 at +0x67 respectively
86, 10, 2, 16 and 20 times. Helper R0 was 0x84 in 54 cases per site
(categories 1 and 4), all writing 1. Category 2 also wrote 1 with R0
zero. A field value alone cannot distinguish these paths.

The slot sites pass R0 to 0x17241d8 and feed its byte into 0x157af50.
Each site yielded +0x8c = 2 for 247 inputs outside 3–11. Inputs 3–11
yielded 5, 8, 11, 14, 17, 20, 23, 24 and 25 respectively. All helper
statuses were zero. Thus only 2 of the reader's special values {2,3,4}
occurred here. Other producers may still generate 3 and 4. Both sites
start after a branch that supplies 2 or calls 0xd53ed0. That classifier
can read configuration through 0xd53dd0, so these trials do not
establish which inputs are reachable on a camera or assign menu names.

### XT2-FILM-12 and XT2-FILM-13 slot source

Run `python3 -B -m tools.xt2_fw.profile_slot_source DIRECTORY` with both
decoded units above. Unicorn 2.1.4, Cortex-A7, ARM mode, 256 instructions
maximum per case. Sorted JSON stdout including LF hashes to
`a964ee194b657b128b7ff8487a3a9ac1fdfa0f2decc6ef38763321da55fb36da`.
The two slices now begin at 0x170cb50 and 0x170d174. R4 points to authored
RAM. Sweep all 256 bytes at R4+0x66 against seven words in R5 and R6
respectively (0, 1, 0x7fff, 0x8000, 0xffff, 0x10000, 0xffff0001).
Counts below apply to **each** site.

| Branch | Cases | Observed path |
| --- | ---: | --- |
| Nonzero byte | 1785 | R0 = 2 directly to the slot helper |
| Zero byte and low halfword zero | 2 | 0xd53ed0 returns 0 to the slot helper |
| Zero byte and low halfword nonzero | 5 | 0xd53ed0 receives the sign-extended low halfword. Halt before 0xce3678 with R0 = 0x189a |

Both completed paths produced helper status zero and exactly one non-stack
write, byte 2 at 0x1c2e988. The configuration-dependent cases had no
non-stack writes before stopping. The argument 0x189a identifies the first
request only. No threshold was supplied or mapped to a physical offset.
The earlier code that provides R4 and the source words remains outside
these slices. Stored byte 2 cannot distinguish the two completed paths.

### XT2-FILM-14 and XT2-FILM-15 threshold dependencies

**Static observation, unit 5.** For a nonzero signed low halfword, the
classifier at 0xd53ed0 visits indices 2 through 12 in order. The dispatch
at 0xd53dd0 selects an entry from 0xd53de4. Each relevant entry supplies
one ID to 0xce3678. The underlying 0xce35f4 combines two bytes from
0xce323c, low byte first. The wrapper sign-extends the halfword.
The resulting dependency is **at most 22 logical store bytes**, 0x189a
through 0x18af inclusive. No copy selection or physical location follows.

At index i the comparison uses ID 0x1896 + 2i. A signed input strictly
below the threshold returns i − 1. Equality continues to the next test
or returns 12 at the last test. No threshold ordering assumption is
needed. Zero returns 0 before this chain. The dispatch also has entries
for 1 and 13, neither requested by this classifier.

**Native caller slices, unit 6.** Injecting each possible return code
separately at both existing post-classifier sites gave zero helper status
in all 26 trials. Results in return-code order 0 through 12 were
`[2, 2, 2, 5, 8, 11, 14, 17, 20, 23, 24, 25, 2]` at each site.
Codes 0, 1, 2 and 12 therefore collide. A restore record derived only
from stored +0x8c would discard the original choice. The trials say
nothing about which codes the actual thresholds permit.

To reproduce with Capstone 5.0.6 and Unicorn 2.1.4, run from the
repository with DIRECTORY set to the verified decoded set.

```sh
python3 -B - "$DIRECTORY" <<'PY'
from pathlib import Path
import sys
from capstone import Cs, CS_ARCH_ARM, CS_MODE_ARM
from tools.xt2_fw.profile_readers import BASE, verify_image
from tools.xt2_fw.profile_callers import Replay, SITES

root = Path(sys.argv[1])
image = (root / "0x00b51000.bin").read_bytes()
verify_image(image)
arm = Cs(CS_ARCH_ARM, CS_MODE_ARM)
arm.detail = True

def read(pc, count):
    return list(arm.disasm(image[pc-BASE:pc-BASE+4*count], pc))

for i in range(2, 13):
    pos = 0xd53de4 + 4*i - BASE
    case = int.from_bytes(image[pos:pos+4], "little")
    key, call, back = read(case, 3)
    assert key.mnemonic == "movw" and key.operands[1].imm == 0x1896 + 2*i
    assert call.mnemonic == "bl" and call.operands[0].imm == 0xce3678
    assert back.mnemonic == "b" and back.operands[0].imm == 0xd53ec8
    load, lookup, cmp, branch = read(0xd53ee0 + 16*(i-2), 4)
    assert load.mnemonic == "mov" and load.operands[1].imm == i
    assert lookup.mnemonic == "bl" and lookup.operands[0].imm == 0xd53dd0
    assert cmp.mnemonic == "cmp" and cmp.op_str == "r4, r0"
    if i < 12:
        assert branch.mnemonic == "blt"
        result, ret = read(branch.operands[0].imm, 2)
        assert result.mnemonic == "mov" and result.operands[1].imm == i-1
        assert ret.mnemonic == "pop" and "pc" in ret.op_str
assert [(op.mnemonic, op.operands[1].imm) for op in read(0xd53f8c, 2)] == [
    ("movge", 12), ("movlt", 11)]
replay = Replay((root / "0x013d4000.bin").read_bytes())
for site in SITES[-2:]:
    results = [replay.run(site, i, 0) for i in range(13)]
    assert all(status == 0 for _, _, status in results)
    print(hex(site.start), [value for _, value, _ in results])
PY
```
