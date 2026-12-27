# X-T2 LOAD-91 · Distributor readback before CPU interface setup

Use [LOAD-90 inputs](2026-12-17-xt2-app-data.md) privately on
08c030e2de21ac398eec97b878b44a4cbc48ccf8 plus this change.

```bash
set -o pipefail
python -B -m tools.xt2_fw.shared_wait "$ROM" "$PRIOR" "$PROBE" "$DAT" "$SFDP" "$BODY" "$PL330" "$LZ" --transfer --consumer --app-stack --app-zero --app-data reference --distributor | sha256sum
```

Preserve the validated peer and sender transaction sequence through
the peer pending-source read and writeback. The primary reads 1 from
0xffff1000 at 0x4920c and stores 1 at 0x49214. The emulator grants
one instruction of write access and restores the read restriction.
Replay both operations against the pinned GICv2 probe.
Its additional read confirms the retained bit and is excluded from
the guest trace. Peer IRQ stays low with no pending SGI source.

In all four cases a further CBAR instruction at 0x492d0 selects the
CPU interface. After seven starts stop at 0x492d8 with R0 0xffff2000.
An exploratory run omitted that second reference substitution and
read low memory. Discard that run. The application needs its own
banked control word next. The peer control is a separate register.

All serialized scheduler and reference address assumptions remain.
No new interrupt delivery, physical address evidence or custom entry.
Unicorn 2.1.4 sorted JSON with newline SHA-256
`5e9b0f91ff1cc5784df68bfc31481d48a5cf0357669e468e5fb09c9c78ab82e8`.
LOAD-90 reference unchanged. LOAD-9 environment,
`python -B -m pytest -q tests/test_xt2_*.py` passed 1032 tests and
259 subtests with one dependency warning.
