# X-T2 LOAD-131 · Resumed task calls the first image

Use babee12b1c8985d09fa1ec2560c1a94df8e0e663 plus this change.
Repeat both [LOAD-130 replays](2026-12-17-xt2-peer-continuation.md)
with `--peer-service` before the pipe. Retain the serialized event
and timer assumptions. The primary stays at 0x402dc. The primary
instruction clock does not advance during these peer starts.

From 0xcf1efc three starts reach a refused fetch at 0xcf202c.
Check the current decoded image digest and the existing peer page
before publishing the next 4 KiB read/execute page. The initial
diagnostic failed on an unverified stack read at 0xcf2038. Verify
only two additional primary stores and publish their eight bytes.

| Primary writer | Adopted stack word | Peer reader |
| --- | --- | --- |
| 0xcf20e0 | 0x10d9ec0 | 0xcf2038 |
| 0xcf20e4 | 0x10d9ec4 | 0xcf203c |

The peer saves two words, reads those two inputs and calls 0x58f84
from 0xcf2040. The first-image service traverses the region in which
the primary previously took a [timer interrupt](2026-12-17-xt2-timer-expiry.md).
Both 500 and 20,000 starts were too short to observe the return.
The complete segment checks 306,755 starts (306,746 within the
service) and 26 ordered data accesses, with stack provenance and
literal reads from verified first-image pages. Pin the SHA-256 of
little-endian u32 PCs and of PC, Unicorn access kind, address and
width tuples. R4–R11 and SP match on return to 0xcf2044, before
its instruction executes. No host-assigned return value or PC.

This return requires continued execution. A parking component would
lose that behavior. No supported extension route, hardware timing,
boot package or camera result is established. Next assess both proposed
component windows against the extended trace including data accesses.

Unicorn 2.1.4, four schedules per event state, sorted JSON with newline,
SHA-256

* clear `7a7228fc03571603e617c0a2ed973f36f7be1916858ca2f0bde7b86995afda08`
* pending `35c30d6b9e2adf5f5707baa9050fc36d0e2387bfd89b7892157cf3b951bccaaf`

LOAD-9 environment, `python -B -m pytest -q tests/test_xt2_*.py`
passed 1,280 tests and 259 subtests with one dependency warning.
