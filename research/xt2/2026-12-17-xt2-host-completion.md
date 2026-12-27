# X-T2 LOAD-142 · CMD0 completion and the first response request

Replay the [LOAD-141 matrix](2026-12-17-xt2-host-command.md) with Unicorn
2.1.4. Add three controller delays to each of 32 command prefixes.
The original guest performs every poll and branch. Model one no-response
CMD0 transmission, with command complete latched only when enabled and
cleared by writing one. The [pinned host](https://github.com/justjake/fujimod/blob/b9528f1c0f36c6e87f0b16d3ebe83f1ccff3d61e/crates/emulator-ip/src/sdhci/host.rs)
documents status masking and clearing. The delays are sensitivity inputs.

| Completion delay in starts | Status reads | Outcome |
| --- | ---: | --- |
| 2 | 2 | CMD8 attempt 28 starts after CMD0 |
| 32 | 7 | CMD8 attempt 58 starts after CMD0 |
| Withheld | Until budget | No second command through 4096 starts |

All 64 finite cases observe status one, clear it, read present state
again and write argument 0x1aa followed by 0x081a0000. Stop at the
command write before processing CMD8. All 32 withheld controls remain
in the status loop. No card replies, storage, physical clock calibration
or hardware operations. This is discovery under reference reset inputs.
The result does not establish SD boot support on a physical X-T2.

Next bound the missing-response path and compare with a standards-based
interface-condition reply before considering any medium.

```sh
set -o pipefail
python -B -m tools.xt2_fw.host_completion "$ROM" | sha256sum
python -B -m pytest -q tests/test_xt2_*.py
```

Expected sorted JSON with newline, SHA-256
`e2c891e7dff163e276282a945d47a138ec367f8aa926c2d147dfe8f927dd7b26`.
