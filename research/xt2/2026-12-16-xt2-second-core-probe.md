# XT2-BOOT-4: first-core request trace and the missing second-core entry

**Evidence class:** direct static observation of the exact verified X-T2 4.41 decoded startup image, plus a bounded one-core Unicorn replay. Register-bank purpose and second-core relationship remain interpretations. No second core, camera, USB, firmware patch, vendor opcode or physical action was executed.

The input is the official 53,543,964-byte `FWUP0010.DAT` (SHA-256 `dd02ec5a862cf0e6f03a519a600ed99435efa442848249945b13ca6d78fabb25`) and the pinned public nine-image startup map described in [XT2-BOOT-3](2026-12-15-xt2-startup-image-set-and-replay.md). `tools.xt2_fw.second_core_probe` requires whole-file digest equality and all nine decoded-image digest matches before replay. It stops at the **first** unmodelled access, without substituting a zeroed peripheral or a flag write. Authored ARM-word tests cover its bounded hook and invalid input.

The actual replay reaches the first unmodelled access after **335,303** instructions: a four-byte write of `0x80000000` to `0xffff1184` from `pc 0x5ab54`, exactly as XT2-BOOT-3 observed. The bounded register trace adds the caller context:

| PC visited | R0 | R1 | LR | Static role, limited to this function |
| --- | ---: | ---: | ---: | --- |
| `0x58c14` | `0x3f` | `0x5bf98` | `0x58bb8` | call with index 63 |
| `0x5a900` | `0x3f` | `0x5bf98` | `0x58c18` | index dispatcher |
| `0x5a8c0` | `0x3f` | `0x5bf98` | `0x5a918` | indexed bit-register writer |
| `0x5ab54` | `0xffff1184` | `0x80000000` | `0x5a8f0` | generic four-byte store |

The target image's small function body at `0x5a8c0` uses the index's upper bits as a register-word offset and its lower five bits as a bit number. For index 63, the observed calculation is `0xffff1180 + 4*(63 >> 5) = 0xffff1184` and `1 << (63 & 31) = 0x80000000`. A related writer at `0x5a880` uses the same index/bit pattern with base `0xffff1100`, which would address `0xffff1104` for index 63. These are concise function facts, not a raw disassembly export or a verified register definition. **Interpretation:** two adjacent indexed bit banks are consistent with interrupt-control functions. That could participate in waking another core, but the first write itself does not encode a reset vector or establish a second-core launch.

The public map declares `cores: 2` but only **one** initial `Pc` entry and one initial register set. The decoded images contain several entry-like words, but the map does not assign any to core 1 or specify its hardware reset mode, stack or register state. The [public FujiMod emulator startup implementation at `83bb914`](https://github.com/justjake/fujimod/blob/83bb91438ca8bb0fda9d0bfdfa90e15ac0911494/crates/emulator-boot/src/application.rs#L300-L345) explicitly **clones that one register set for each declared core**. Its [ARMv7-A board model](https://github.com/justjake/fujimod/blob/83bb91438ca8bb0fda9d0bfdfa90e15ac0911494/crates/emulator/src/board/armv7a.rs#L365-L380) distinguishes modeled cores with MPIDR `0x80000000 | core_index`. These are GPL-2.0 public-source observations, not code copied here, and establish an **upstream emulator model** for a second start at the same PC. They do not prove the X-T2's physical reset state. This probe deliberately does not run a second instance without implementing and labeling that model's core identity and shared-memory behavior. XT2-BOOT-3's phrase “dual-core startup handshake” should remain an **interpretation**, not an established hardware mechanism; this note narrows that earlier wording. The polled word `0x5bf3c` and request word `0x5bfe4` are observed in the first-core loop, but their other-core producer/consumer is not yet verified.

**Rejected immediate two-core method (local capability check):** On pinned Unicorn 2.1.4 with the Cortex-A7 model, `cpr_read(15,0,0,0,5,el,False)` returned MPIDR `0x80000000` for both `el=0` and `el=1`. Calling `cpr_write` for the same register with `0x80000001` returned normally but subsequent reads still gave `0x80000000`. Two plain Unicorn instances would therefore both present core-0 identity here. Merely cloning the PC/registers without a functioning distinct-MPIDR model would not reproduce upstream's two-core setup. This is a backend capability observation, not a claim that all Unicorn builds behave the same way. No guest instruction or firmware byte was patched to force a result.

Reproduce without writing private images to the repository:

```sh
python -B -m tools.xt2_fw.second_core_probe \
  --startup-map /private/application-startup.generated.json \
  --update-file /private/FWUP0010.DAT \
  --watch 0x58c14 --watch 0x5a900 --watch 0x5a8c0 --watch 0x5ab54
python -B -m pytest -q tests/test_xt2_second_core_probe.py \
  tests/test_xt2_startup_replay.py tests/test_xt2_startup_image_set.py
python -B -m tools.doc_check
```

**Next concrete offline action:** qualify a backend that can supply distinct MPIDR values and shared memory for the public emulator's cloned-register two-core **model**, then report whether that model clears the observed flag without an injected ack. The remaining hardware-fidelity gate is core 1's actual reset entry/state from a verified ROM/loader trace, plus the indexed bank's behavior. A board model and component reachability remain unverified. This dependency blocks a *hardware-grounded* two-core replay, not independent offline X-T2 work.
