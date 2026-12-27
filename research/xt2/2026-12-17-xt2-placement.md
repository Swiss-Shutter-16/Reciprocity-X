# X-T2 LOAD-132 · Stock placement exclusions

Use 1639b5b1e4b0725ad81ab912b9de15cbb67fdf95 plus this change.
Use the LOAD-2 pinned B inputs
from FujiMod b9528f1c0f36c6e87f0b16d3ebe83f1ccff3d61e and the
unchanged private X-T2 4.41 DAT. Input SHA-256 values

* DAT `dd02ec5a862cf0e6f03a519a600ed99435efa442848249945b13ca6d78fabb25`
* startup map `ad482f68bfbc164040926b1d3c033c4765744e9455d55754ba3fe765035282c1`
* recipe catalog `34afb1eaef1ad2d2d7c64accce8002ae3c60b873d8062d1991b0df6d550850c2`

```sh
python -B -m tools.xt2_fw.placement \
  --startup-map "$FUJIMOD/catalog/firmware/xt2/4.41/application-startup.generated.json" \
  --recovery-recipes "$FUJIMOD/catalog/recovery/recipes.generated.json" \
  --update-file "$DAT"
```

The in-memory reference reproduced ten initialized regions, five unapplied
RAM edits and 46,505,984 bytes, SHA-256
`2b134fc457ae9f6957dca509ee7e2fb5ed2ba8aecfbe906bc595976f8d798179`.
Pin the canonical X-T2 row separately (sorted compact JSON, SHA-256
`b242596176acd2b740d2ef60e1798e6773f6aea17339caf40b36b9fff4ebd446`).
A zero-filled reservation and an equal-sized empty gap can hash identically.

| Range | Bytes | Covered by BSS | Beyond reference |
| --- | ---: | ---: | ---: |
| Isolated window at 0x2000000 | 589824 | 589824 | 0 |
| Isolated component at 0x2000000 | 104 | 104 | 0 |
| Isolated marker at 0x2010000 | 24 | 24 | 0 |
| Proposed window at 0x2e70000 | 589824 | 0 | 589824 |

All four have zero initialized-image overlap. The recipe's BSS interval
0x1aaa000, 0x24b7000) covers the default code and marker. Retain those
addresses only for the [isolated test.
The other proposal starts 0x216000 bytes beyond the reference end at
0x2c5a000. This refines the [startup image comparison](2026-12-15-xt2-startup-image-set-and-replay.md).
Neither a gap nor a lack of observed accesses grants ownership.

Static recovery plan evidence only. The command writes no package and
never grants placement. Physical RAM capacity, runtime aliases, BSS
clearing time, executable permissions and a loader transfer remain open.
Next check whether the documented stock loader has an independently
evidenced input extent covering the proposed region. No inferred expansion
or replacement of stock code.

Python 3.12, LOAD-9 environment, `python -B -m pytest -q tests/test_xt2_*.py`
passed 1,296 tests and 259 subtests with one dependency warning.
