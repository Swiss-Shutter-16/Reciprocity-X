# X-T2 LOAD-103 · Peer startup from the suspended ROM state

Use [LOAD-102 inputs](2026-12-17-xt2-app-resume.md) privately on
e83d317800ff1c57790b77e9d52548200dc0098f plus this change.

```bash
set -o pipefail
python -B -m tools.xt2_fw.shared_wait "$ROM" "$PRIOR" "$PROBE" "$DAT" "$SFDP" "$BODY" "$PL330" "$LZ" --transfer --consumer --app-stack --app-zero --app-data reference --distributor --interface --arguments --consumption --spi --app-timer --app-stop --reload --app-range --app-bytes --decoded --resume-call --peer-entry | sha256sum
```

## Serialized transfer

Hold the primary at 0x41f74 after the LOAD-102 wait. Preserve the
peer's own ROM registers and stack. In a first-schedule control the
peer stops at 0x16c on the write-only page containing 0xf7d0. Model
read visibility of the primary's checked pair at 0xf7d0 and 0xf7d4.
Require seven stock starts, exactly five reads and a denied fetch at
0x57980. Pin R0–R12, SP, LR and CPSR together. R0 is 0xcf7c60,
R1 is 0x1bad8, SP is 0x1fca0 and LR is 0x98ec.

Grant execution on six whole pages checked against the first image.
Share only six matching stock data words on the mixed page plus
the [primary store](2026-12-17-xt2-app-data.md) of 2 at 0x5bac8.
Require the peer to read it at 0x5896c. Apply the existing peer MPIDR
model at both 0x579a4 and 0x48cd8. The first selects the peer stack
ending at 0x86000. Every stack read must match an earlier guest
store. Leaving the second identity as native in a diagnostic led
to a repeat of the primary's table clear at 0x108000.

## Translation and limits

Without visibility of the [primary table](2026-12-17-xt2-app-zero.md)
the first schedule raised a CPU exception after 0x58ca0 with PC
0x58ca4. Map the live 16 KiB table read-only after verifying its
digest. No instruction is skipped. All four schedules reach the same
refused read of 0x7f3c8 at 0x57c38 with SP 0x85fe4 after 194,745
application starts and 66 explicit memory accesses. Next check
the primary's store at 0x57ca4 before sharing that word. The model
does not establish cache coherence, concurrency, a peer acknowledgment
or a custom component handoff.

Unicorn 2.1.4 sorted JSON with newline SHA-256
`a038ffb8340f628869e20bac1aadb16d854cac27b70045be88c1dbd9c825ecf4`.
LOAD-9 environment, `python -B -m pytest -q tests/test_xt2_*.py` passed
1,080 tests and 259 subtests with one dependency warning.
