# X-T2 LOAD-74 · Stock result store and second serial setup

Use the private inputs and serialized assumptions from
[LOAD-73](2026-12-17-xt2-peer-readback.md), refreshed base
6ed171d1274bfa865ea8e681918f7b6e2f19b4f4.

```bash
set -o pipefail
python -B -m tools.xt2_fw.peer_wake "$ROM" "$PRIOR" "$PROBE" --compare-dat "$DAT" --peer-stack --shared-timer "$SFDP" --peer-record --peer-serial --peer-bank --peer-send --peer-readback --peer-data | sha256sum
```

In four schedules with each of two disconnected serial models, the
store from 0x7b8 writes the selected result to 0x1bc18. Keep that page
write-only to guest code and check its contents from the host at stop.
The next low data read at 0x7c4 is of 0xe978, the unchanged first
stock word from the earlier peer read. The original result remains in
RAM without a guest read from that page.

Retain the serial page. Offset zero now reads back 15 from the first
configuration. The remaining setup accesses match the first setup.
The second selection clears latch bit zero again. After the final
zero receive, protect the serial page. All eight traces stop at
0x8970 attempting a word store to 0xfff2a060 after 1812 low starts
and 349 stack accesses. The attempted second send digest agrees
across both cases and differs from the first. The second word does
not reach the modeled controller. No evidence yet for the physical
endpoint, later dependence on this result or peer release.

Next follow successive transfers with the same disconnected assumptions
and compare the first difference in control flow or unsupported access.

Unicorn 2.1.4 sorted JSON with newline SHA-256
`448a7c9b6c268428bdda02ea3419a43b0c4b399b59587b06323d933f5771eaee`.
LOAD-73 digest unchanged. LOAD-9 environment,
`python -B -m pytest -q tests/test_xt2_*.py` passed 884 tests and
259 subtests with one dependency warning.
