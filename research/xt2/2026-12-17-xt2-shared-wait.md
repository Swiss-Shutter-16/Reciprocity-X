# XT2-LOAD-85 · Both processors leave their waits

Base d2a244c763e834066ef057288b2f4256d92a624a plus this change.
Use [LOAD-84](2026-12-17-xt2-peer-continuous.md) inputs and the
trusted private LOAD-70 PL330 and LZ probes.

```bash
set -o pipefail
python -B -m tools.xt2_fw.shared_wait "$ROM" "$PRIOR" "$PROBE" "$DAT" "$SFDP" "$BODY" "$PL330" "$LZ" | sha256sum
```

Run the LOAD-70 erased-tail, active fill, adjacent and following
variant first. Require the exact no-peer receipt, including the
4,000-start wait on the still nonzero word. Retain the four stopped
contexts. Repeat the sender checkpoint independently and match the
timer epochs. Pair in schedule order. Use 16 and 64 ADC ticks for
the first two, then the same durations with idle serial. This samples
four combinations, with duration correlated with primary fill state.

Only two words are shared for this experiment. Both begin nonzero.
Stock primary has cleared 0xe984. The live peer write callback
mirrors the validated 0xa50 transaction into suspended primary RAM.
Keep the peer refusal at 0xa74. Remap for exactly one read from
primary 0xe984, retry the faulting instruction and check the guest
destination register. Resume primary and check its actual 0xe988
read and register. No host assignment of PC or guest registers.

| CPU | Starts through load | Following PCs before 0x164 | Stack reads |
| --- | ---: | --- | ---: |
| Peer | 1 | 0xa78, 0xa7c, 0x454, 0x784, 0x788 | 11 |
| Primary | 162 or 185 | 0x748, 0x74c, 0x784, 0x788 | 5 |

Both loads return zero. Check every address and width through the
return. No other data access occurs. Stop before executing 0x164.
The contexts retain distinct RAM, device histories and timer
trajectories except for this explicit visibility test. No claim
of simultaneous scheduling, full memory coherence, physical timing,
image entry or custom execution. Next trace primary from 0x164 and
check any further shared dependencies before extending the model.

Unicorn 2.1.4 sorted JSON with newline SHA-256
`e0b388a2ca8f82c841391a4e31500569759a6172720925ff4a90daf658306be3`.
In the LOAD-9 environment `python -B -m pytest -q tests/test_xt2_*.py`
passed 989 tests and 259 subtests with one dependency warning.
