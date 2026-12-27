# X-T2 LOAD-92 · Banked interface and first 192 argument bytes

Use [LOAD-91 inputs](2026-12-17-xt2-app-distributor.md) privately on
444a51b59c089c49c8ebb4d0f52361fa1532bf4e plus this change.

```bash
set -o pipefail
python -B -m tools.xt2_fw.shared_wait "$ROM" "$PRIOR" "$PROBE" "$DAT" "$SFDP" "$BODY" "$PL330" "$LZ" --transfer --consumer --app-stack --app-zero --app-data reference --distributor --interface | sha256sum
```

Require a separate primary control register. Stock reads zero
at 0xffff2000, writes 1 and writes 255 to 0xffff2004. Replay these
transactions with the earlier GIC history against the pinned model.
The two final control and mask reads are probe-only checks. The
peer stays quiet. No new IRQ is injected.

All four schedules reach the same boundary after 240 starts.
The application stores the [entry R0](2026-12-17-xt2-stock-transfer.md)
value at 0x7f4f8 and copies 48 words from the entry R1 buffer at
0x1bad8 into 0x7f4fc. Verify each read and write and compare both
regions. R0 and R1 now hold the destination and source bases.
R2 holds 0x170. R4 and R5 point at 0x7f5bc and 0x1bb98.

Stop at 0x594d0 before reading the first peer record. Exclude exploratory
runs that continued with the primary's stale copy. The LOAD-85 model
shares only the wait words. Next compare the actual validated peer
writes against the primary's pre-copy memory. Neither the full copy
length nor a custom component handoff follows from this prefix.

Unicorn 2.1.4 sorted JSON with newline SHA-256
`3fd04c88b2bb4aa017a8d074658023de06894228570e77b6e501d85dce814e78`.
LOAD-91 unchanged. LOAD-9 environment,
`python -B -m pytest -q tests/test_xt2_*.py` passed 1036 tests and
259 subtests with one dependency warning.
