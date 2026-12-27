# XT2-FILM-7 native constructor through film selection

Run `python -B -m tools.xt2_fw.film_constructor DIRECTORY` with the three
verified 4.41 images
and Unicorn 2.1.4. The command checks a partial execution. All 512 trials
reached the same unsupported read. **Zero constructor returns.**

Enter 0x157b31c in ARM mode on a Cortex-A7 with zeroed profile in R0,
record in R1, R2 and R3 zero, 10,000 instruction limit. Record byte +9
varies through 0..255 and other bytes are zero. Set RAM pointer 0x1025344
to 0x2c68000 with a zeroed page at +0x9000. Fill +0x9130 through +0x913b
uniformly with either 0 or 255. These are authored inputs. No private
settings, storage selection or boot sequence enters the replay.

| PC | Observed byte operation |
| --- | --- |
| 0x157b3bc | profile +0x51 receives 1 |
| 0x157b3c4 | read record +9 |
| 0x157a698 | write profile +0x52 |
| 0x157b3d0 | read record +9 |
| 0x157b2e4 | write profile +0x53 |
| 0x157b42c | read record +9 again |

The two fields matched the standalone mapping and flag
both at write time and at the stop. This connects both setters in one
native call. It does not identify film names or prove independence from
every possible input. The earlier source-to-record run remains separate.

0xce3254 reads offsets 0x9130, 0x9131, 0x9130 and 0x9133..0x913b in order.
The next ID at 0xce31b8 is 0x1a3d40, beyond the 0x4a000-byte store.
Before a corresponding data read, PC 0xcfb4c8, LR 0xce31dc, attempts
a byte read at unmapped 0x10c0090. Trace that global's initialization
before modeling the extended ID. Never index the backup with that ID.

CLI stdout SHA-256 including newline
`aae0a0c1ac0c193fe44139bd11cde44d917af77949dc35707fe39d513974c7e3`.
In Bash, `python -B -m pytest -q tests/test_xt2_{constructor_read,film_constructor,film_record,film_field_writer,profile_readers}.py`
passed 34 tests. Missing observations, changed stop and lost state are rejected.

## XT2-FILM-8 native return with authored extended RAM

Run `python -B -m tools.xt2_fw.film_constructor DIRECTORY --extended`
with the same images and Unicorn version. Default mode retains the
XT2-FILM-7 stop and identical stdout. Extended mode makes two separate
changes to the original harness.

1. Execute the native setter 0xcfb4d8 once per group with R0 equal to
   0, 1 or 2, then protect the global page against writes. These constants
   occur immediately before direct calls in unit 5 at 0xd0c80c, 0xd0c818
   and 0xd0c824. They are test cases, with no claim about active state.
   Map three extra read-only pages for offsets 0x1a3d40, 0x46c0 and
   0xb7b0 relative to 0x2c68000. Set those three bytes to the same
   authored fill as 0x9130..0x913b, leaving other page bytes zero.
2. Supply R2 = 0x3300000 with six ASCII bytes ABCDEF at +8. The stock
   caller at 0x167acc8..0x167acd0 passes R5 + 0x27d0. The isolated
   harness instead provides its own buffer. With R2 zero and the added
   pages, an exploratory run stopped reading address 8 at 0xcf2d08,
   LR 0x157b714. The call at 0x157b710 copies six bytes from R2's
   original buffer +8 into profile +0x13e.

In unit 5, 0xce31b8 saves the ID, calls 0xcfb4b8 for 0x1a3d40,
then restores the ID from R4 at 0xce31f8. All three groups observed
one byte read from 0x10c0090 at 0xcfb4c8. The read at 0xce3254
used **0x2e0bd40** in every case. No translation to an in-store offset
occurred. The extended RAM source remains unknown. Flash offsets cannot
be inferred from this address.

All 3 × 2 × 256 trials reached the harness return address with restored
SP, retained +0x51..+0x53, another record +9 read at 0x157b6d0 and
the marker at profile +0x13e. CLI stdout SHA-256 including newline
`3d7ce638a72c5a409df72236d6937a18dbb3184c34b76565f8b369bbb409d561`.
The prior focused command passed 36 tests. With Debian LLVM 19.1.7
and TMPDIR on shared memory, `python -B -m pytest -q tests/test_xt2_*.py`
passed 492 tests and 259 subtests. Next exercise the upstream producer
at 0x167a578 through the native call. Boot provenance remains separate.
