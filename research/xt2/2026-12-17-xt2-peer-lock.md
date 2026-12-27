# X-T2 LOAD-129 · Serialized lock release and wake

Use 124400fe2963f1d0d3f425e90b838aac966e0d3c plus this change.
Repeat the [LOAD-128 replay](2026-12-17-xt2-peer-frame.md) twice,
appending `--peer-lock clear` and `--peer-lock pending` respectively
before the pipe. The choice sets the peer event bit at this boundary.
Earlier event history is not inferred. Primary event state begins
clear and no primary wait occurs in this window.

The latest primary store at 0x48e04 produced a nonzero word at
0x5bf98. Publish it before the peer exclusive load. An unmodified
Unicorn 2.1.4 diagnostic returned UC_ERR_INSN_INVALID on the WFE at
0x48df4 with PC advanced to 0x48df8. The replay explicitly models
unconditional A32 WFE and SEV by instruction word, following the
two-core convention. Count the
modeled starts and require unchanged register snapshots except PC.
Neither an arbitrary invalid instruction nor a firmware address
generates a wake.

With an initially clear event the peer waits after five starts.
A pending event allows a further 15 starts and a second WFE. In
both cases suspend the peer until the primary runs 11 starts from
0x402b0 through the SEV at 0x402d8. Check the ordered guest stores
to 0x5bf8c, 0x5bfa4, 0x5bfa0 and 0x5bf98, the last clearing the
lock. Publish only these four words and hold the primary at 0x402dc.

The peer retries the exclusive load after wake. Both runs check the
same 59 starts and 16 accesses through the peer's own release and
SEV. Stop at 0x56788 before reading more of the adopted stack. These
serialized observations do not establish hardware exclusivity, cache
coherence, custom execution or physical boot.

The peer writes a nonzero lock at 0x48e04 and clears it at 0x48ea0.
Unicorn 2.1.4, four schedules each, sorted JSON with newline, SHA-256

* clear `4e74dc38929047620048528d453cfb0d774d4b3a29ed3fd743bc6895e99acd1a`
* pending `4476bd7daf43b01a5d6d0c1e8f1b8541293928861076f1381adb8639f06af370`

LOAD-9 environment, `python -B -m pytest -q tests/test_xt2_*.py`
passed 1,248 tests and 259 subtests with one dependency warning.
