# XT2-FILM-9 native producer through profile construction

Run `python -B -m tools.xt2_fw.film_pipeline DIRECTORY` using Unicorn
2.1.4 and the three pinned stock 4.41 images.
The earlier producer test stops at the first getter. This experiment starts
at the same 0x167a578 and runs without replacing a call or manually
transferring a field. The hooks record accesses and calls only.

Inputs in ARM mode on Cortex-A7 are R0 source 0x3300000, R1 profile
0x3100000, R2 record 0x3400000 and R3 zero. Clear the stack, profile
and record for each trial. The zeroed source has +0x450=44, +0x45d=6,
+0x464=selector (0..255), +0x859=variant (0..5) and ASCII ABCDEF at
+0x27d8. Set the store pointer at 0x1025344 to 0x2c68000. Supply a
read-only zeroed 0x4a000-byte store and zeroed pages at 0x10c0000
and 0x2e0b000. All configuration and source inputs are synthetic.

| Stock PC | Observation |
| --- | --- |
| 0x167a638, 0x167a63c | Read source +0x464 and write the selector to record +9 |
| 0x1679440 | Read source +0x464 again |
| 0x157b31c | R0 profile, R1 record, R2 source +0x27d0, LR 0x167acd4, record +9 intact |
| 0x157b3c4, 0x157a698 | Read record +9 and write mapped byte to profile +0x52 |
| 0x157b3d0, 0x157b2e4 | Read record +9 and write flag to profile +0x53 |
| 0x157b42c, 0x157b6d0 | Two further record +9 reads |
| 0x167acd4 | Constructor returned to producer |

All 1,536 producer calls reached 0x3200000 with restored SP within
20,000 instructions, retaining +0x51=1, the [expected mapped pair](2026-12-17-film-constructor.md)
and all six marker bytes at profile +0x13e. This links the two native
stages on these inputs. The source's actual menu producer, enum names,
live configuration and photographic effect remain unverified.

CLI stdout SHA-256 including newline
`3087694984b2bfd2a105f99053e6fc62b36a68279f096ac3de4a0759d565932a`.
In Bash with Debian LLVM 19.1.7 and TMPDIR on shared memory,
`python -B -m pytest -q tests/test_xt2_*.py` passed 512 tests and
259 subtests including 20 focused tests for missing observations, wrong
call state, lost profile fields and invalid image identity.
