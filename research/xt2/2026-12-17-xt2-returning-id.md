# LOAD-193 · Returning a build ID without a fixed write buffer

The isolated v1 test writes a record
and parks. A caller that needs to continue cannot use those semantics.
This separate C experiment returns one 32-bit word per call. It leaves
v1 and the stock baseline unchanged.

## Reproduce offline

Use Python 3.12.14, Unicorn 2.1.4 and trusted LLVM 19.1.7 tools on PATH.
No firmware, SD input, camera or prebuilt component is needed.

```sh
python -B -m tools.xt2_fw.returning_id
python -B -m pytest -q tests/test_xt2_returning_id.py
```

The checker builds the
function in two temporary directories
and requires identical object, ELF and flat files. It checks the single
read/execute ELF segment against the flat bytes and the non-executable
stack declaration. No binary is published. The profile ID covers source,
flags and test layout. A compiler change can change the artifact hash
without changing the profile ID.

| Item | Observed value |
| --- | --- |
| Profile ID, little-endian word order | `f125118426a32fde88341c3d81f99ce5` |
| Source SHA-256 | `79a642fcb2e1e1b139c9fc0640f03a1c7a8d6071a456ad0bec943fc0c4519089` |
| Object SHA-256 | `aac50f878cf832054348468dbf911e333c31430357f201f7ad408ca996c75094` |
| ELF SHA-256 | `4cf041f480d7fcdffe4e444670c4db1b8e83ff28abfc7d868ccc69e50f720673` |
| Flat SHA-256 | `3269dcb6cf7cd1eabd082d8a1d48db85a01a5a2c664c74f33794ab525c113205` |

## What was observed

The host supplies eight independent calls on one isolated Cortex-A7,
each with a distinct return address. It checks the result in R0, the
return PC and unchanged R4–R11 and SP. Four valid indices reconstruct
the ID. Three out-of-range indices return zero. Repeating index zero
returns its original word. Each call has a 64-instruction limit. Only
one read/execute page exists, so guest writes fault. The checker stops
at each return address before executing any caller instructions.

Negative controls cover an attempted store, an infinite loop, reversed
words, an invalid index response, wrong identity and unequal rebuilds.
This tests a subset of AAPCS32 on a synthetic machine. It does not
establish a stock call site or that real startup continues after return.

## Integration limits

The X-T2 4.41 [placement exclusions](2026-12-17-xt2-placement.md)
still apply. The test address is arbitrary and confers no ownership.
The [pinned SDK](https://github.com/justjake/fujimod/blob/b9528f1c0f36c6e87f0b16d3ebe83f1ccff3d61e/SDK.md)
documents host camera operations. It supplies no X-T2 firmware callback
contract for this experiment. A supported caller, executable allocation,
observable result consumer and continuous stock trace remain unverified.
