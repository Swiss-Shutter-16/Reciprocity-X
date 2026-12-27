# X-T2 LOAD-104 · Stock request and reply across the two live contexts

Use [LOAD-103 inputs](2026-12-17-xt2-peer-entry.md) privately on
f77714350b001af56935591708844c7b099aa810 plus this change.

```bash
set -o pipefail
python -B -m tools.xt2_fw.shared_wait "$ROM" "$PRIOR" "$PROBE" "$DAT" "$SFDP" "$BODY" "$PL330" "$LZ" --transfer --consumer --app-stack --app-zero --app-data reference --distributor --interface --arguments --consumption --spi --app-timer --app-stop --reload --app-range --app-bytes --decoded --resume-call --peer-entry --peer-data | sha256sum
```

## From shared initialization to the peer wait

Require exactly one primary write at 0x57ca4 to 0x7f3c8 and compare
its value with the live word before sharing. The peer reads it, restores
seven stack words from its own stores and clears the primary request
at 0x5bfe4. Reuse reference CBAR and peer MPIDR. Replay every banked
operation against the Rust GICv2 model including the earlier primary
interface and SPI 63 operations. The peer sees control bit 1, writes
1 and mask 255, enables lines 0 and 1 and reads back priority word
0x78 between its two priority writes. No interrupt is injected.

The primary remains suspended throughout this 4,096-start window.
The peer reads the unchanged primary word at 0x5bf3c, then sees
its own zero at 0x5bfe4 for 1,328 reads. This explains why simply
running the peer longer cannot demonstrate a fresh request.

## Schedule at the boundary

Mirror the peer clear into the primary. For each slice below require
the exact instruction sequence and data operations. Propagate only the
guest-written word from memory after each slice.

| Context | Starts | Operation |
| --- | ---: | --- |
| Primary | 4 | Execute the loop again, store nonzero at 0x5bfe4 and read the old 0x5bf3c. |
| Peer | 7 | Read the new request at 0x48d84 and store zero to 0x5bf3c at 0x48d9c. |
| Primary | 9 | Repeat the request, read zero at 0x41f70 and leave the loop. |

All four earlier timing variants use this same serialized exchange.
The primary reaches 0x41f88 and the peer reaches 0x48da0. This
reproduces the map-model writer
from both live ROM contexts without importing map registers, a stub
or an authored reply. The scheduling and visibility model cannot
establish physical timing or general progress. Next follow both
continuations and check the next shared word. No custom code ran.

Unicorn 2.1.4 sorted JSON with newline SHA-256
`68f2c7361cf99405b426c2f296ac0f2e9f0a4a6247489b57dba1d24ca71e4d8b`.
LOAD-9 environment, `python -B -m pytest -q tests/test_xt2_*.py` passed
1,085 tests and 259 subtests with one dependency warning.
