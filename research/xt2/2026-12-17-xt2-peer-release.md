# X-T2 LOAD-105 · Second barrier and per-core selection

Use [LOAD-104 inputs](2026-12-17-xt2-peer-exchange.md) privately on
efc4e1a849b611af5197a66dafcd2d23d783a4cb plus this change.

```bash
set -o pipefail
python -B -m tools.xt2_fw.shared_wait "$ROM" "$PRIOR" "$PROBE" "$DAT" "$SFDP" "$BODY" "$PL330" "$LZ" --transfer --consumer --app-stack --app-zero --app-data reference --distributor --interface --arguments --consumption --spi --app-timer --app-stop --reload --app-range --app-bytes --decoded --resume-call --peer-entry --peer-data --peer-release | sha256sum
```

## Which word releases the peer?

The earlier map replay correctly
identified the reply writer. Its description of the following wait
requires correction. The peer reads 0x5bf38 at 0x48da4. The request
at 0x5bfe4 stays nonzero throughout the second barrier.

Observe the primary initializing 0x5bf3c and 0x5bf38 twice at
0x48594 and 0x48598, then writing 0x5bf38 at 0x41f44. Verify both
live words before the exchange. Mirror the latter word before the
first peer read. Hold the primary for 24 peer starts and eight
nonzero reads. The primary executes one store at 0x41f88. Mirror
that cleared word. The peer takes five starts to reach a denied
fetch at 0x400c8. The primary also reaches 0x400c8 from 0x41f8c.

## Distinct slots

Verify the common page against the first image. Both cores execute
the same ten starts through 0x400ec with the established identity
model at 0x400cc. At 0x400e4 the primary reads 0x5bfb4 and the
peer reads 0x5bfb8. Check eight byte clears, a primary slot write
and three pairs of word stores at 0x48a6c. The final primary slot
is nonzero and the peer slot is zero. Require the actual last values
before sharing the peer slot, even though its backing memory also
defaults to zero.

All four serialized runs agree. The peer repeats eight times while
the primary is held, then the primary advances to 0x400f0 in one
iteration. This window does not reproduce or exclude the later
0x48df8 fault from the map replay. Next follow primary stores to
the peer slot, retaining stack and periodic timer provenance. No
component, packaging or physical boot evidence follows from this.

Unicorn 2.1.4 sorted JSON with newline SHA-256
`8bbd1e20167dd42278b91c14baaf0a1dd47fce7aca81fe0c90b1aa0751cbc8dc`.
LOAD-9 environment, `python -B -m pytest -q tests/test_xt2_*.py` passed
1,090 tests and 259 subtests with one dependency warning.
