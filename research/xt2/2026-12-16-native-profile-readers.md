# Native profile-reader replay

XT2-FILM-1, bounded offline experiment. This extends the ARM-mode correction
in the unit-decode note, not a new film-name map.

## Inputs and execution

Decoded stock unit 5: 4,584,284 bytes, SHA-256
`992b9f207182cc10ab28e777a44cbcaac6fc15bfad14a977a943819cb0c7433e`,
mapped at `0xb51000`. The input is reproducible from the already verified
official 4.41 DAT and nine-image startup map; keep its bytes private.

`tools.xt2_fw.profile_readers` verifies that identity before execution.
Unicorn 2.1.4, Cortex-A7, ARM entry, CPSR `0x13`. The image is read/execute;
authored 4 KiB profile and stack pages are read/write and nonexecutable.
R0 points to profile `0x3100000`, R1 to output `0x3100800`, SP to `0x3000800`,
LR to the harness stop address `0x3200000`. Other registers/profile bytes and
stack are zero. Every call must write an output byte and return within 256
instructions. Invalid memory accesses fail; no peripheral or discovery substitution.

Both `0xd0f0ac` and `0xd0eef4` write their byte through **R1**, rather than
returning the selected value in R0. The first harness attempt supplied no R1
output pointer and correctly failed on the store at `0xd0f108`. That is a rejected
calling-convention assumption, not a board dependency. The corrected harness
completed every case below.

## Observed selection

Slot reader `0xd0f0ac`: 3,072 cases, all 256 values of `+0x8c`, crossed with
`+0xf7` in `{0,1,255}` and `+0x70` in `{0,1,2,255}`. If `f7 != 0` and `8c`
is 2/3/4, output is respectively 0/1/2. Otherwise `70` equal to 1/2 gives 4/5,
and other sampled values give 3. Nonzero f7 alone does not force a special slot.

Mode reader `0xd0eef4`: 3,072 cases, all 256 values of `+0x67`, crossed with
`+0x44` in `{0,1,2,255}` and `+0xb0` in `{0,1,255}`:

| `67` | Byte written through R1 |
| --- | --- |
| 1, 2 | 1 |
| 3, 4 | 4 if `44 == 1`, otherwise 3 |
| 5, 6 | 2 |
| Other | 2 if `44 == 2`; otherwise, if `b0 == 1`, 2 when `44 == 1` and 1 otherwise; else 0 |

An independent evaluation of those static rules against every emitted range
matched all 6,144 cases. This confirms bounded native behavior and the ARM-state
interpretation; it does not establish camera-menu/film/DR names, profile writers,
actual profile reachability or photographic effects. Flags are sampled, not exhaustive.

## Reproduction and next dependency

Three additional native calls start at the real `film_curve_select` entry
`0x15703f8` using verified unit 6 (7,168,000 bytes, SHA-256
`303af230324e4ffe536d590b78d0ab4f94d8f8799079e9b96e13b434d7165222`).
The actual caller supplies two output pointers on its authored stack. Both reader
returns complete before execution stops **before** config accessor `0xce35e4`
with property ID `0xb5`. No config return value is supplied. Observed (mode,slot)
pairs are (0,3), (4,2), (1,5) for the three profiles recorded in the report.
Thus the reader ABI and selection rules are also exercised from an existing
firmware caller, with the config-store dependency explicitly left unresolved.

```
python -B -m tools.xt2_fw.profile_readers PRIVATE_UNIT5 > PRIVATE_REPORT.json
python -B -m tools.xt2_fw.profile_readers PRIVATE_UNIT5 --unit6 PRIVATE_UNIT6 > PRIVATE_CALLER_REPORT.json
python -B -m pytest -q tests/test_xt2_profile_readers.py
```

Observed report SHA-256:
`fa937bc59992723b9e83a35a33bd611fd8fb05cee4ce802c89a5949c29b26f6f`.
Six authored harness tests pass: output-pointer ABI, repeated calls, bounded
loop failure, unmapped-read failure, wrong-image rejection, and missing-output
failure and wrong unit-6 identity (repeated calls share the ABI test). Caller report
SHA-256 is `6bca0617e717a64f50318fef695480da420883f884e70240fad78298856e6fa6`.
No firmware bytes committed.

Next bounded step: trace the profile-field producers and config-store binding
before assigning menu semantics. A full Ghidra project is not
required to reproduce this function-level evidence. Stock loader execution and
the VM's witness/toolchain task remain separate dependencies.
