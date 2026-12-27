# X-T2 LOAD-128 · Stock task frame on the peer

Use d9defc08b515f4a1679fb7c71f74ad2cecc48c34 plus this change.
Rebuild the [timer probe](2026-12-17-xt2-app-timer.md). Append
`--peer-frame` before the pipe in the [LOAD-127
replay](2026-12-17-xt2-peer-scheduler.md).

Keep the primary paused at 0x402b0. Both SPs point at 0x10d9e4c.
Record guest writes from before the application transfer. Check the
last writer, width and live value of every byte in each source word.
Only transfer the following stack intervals, with ends excluded.

| Range | Guest store PC | Words |
| --- | --- | ---: |
| 0x10d9e4c to 0x10d9e54 | 0x4025c | 2 |
| 0x10d9e54 to 0x10d9e78 | 0x4021c | 9 |
| 0x10d9e78 to 0x10d9e90 | 0x48af0 | 6 |

Other stack reads require a previous peer write. Check task fields
0x70abc and 0x709ac against 0x4bf90 and 0x4c010, the byte at
0x7f351 against 0x5690c and all four zero bytes at 0x70a90 against
individual stores at 0x593c8. Preserve peer region changes.
After the 93 primary starts including the retry, channel 15 at the
frozen tick 695016 or 695046 reads 264984 or 264954. Four Rust tests
and both routing comparisons passed.

The peer consumes all 68 bytes. The path through 0x40198 and 0x4019c
continues at 0x48bc4 and returns through 0x48bd8 to 0x56764. Stop
after 170 starts and 81 accesses at 0x48de4 with SP 0x10d9e90.
Check the next scheduler read at 0x5bf98 before continuing. No
physical cache coherence, unrestricted concurrent execution, custom
entry or bootable packaging is established.

Unicorn 2.1.4, four schedules, sorted JSON with newline, SHA-256
`8d2588dc3f4e245e5a79e8f897df716c277bcd641d45e70734a8943bc5454153`.
LOAD-9 environment, `python -B -m pytest -q tests/test_xt2_*.py`
passed 1,236 tests and 259 subtests with one dependency warning.
