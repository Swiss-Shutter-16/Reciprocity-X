# X-T2 4.41 DAT additive checksum delta (XT2-DAT-3)

**Evidence class:** static observation of a verified official update, plus an independently authored read-only comparator and synthetic tests. This is not vendor checksum validation, update packaging, emulator execution or camera acceptance.

The original 4.41 `FWUP0010.DAT` in private scratch matches the pinned 53,543,964-byte SHA-256 `dd02ec5a862cf0e6f03a519a600ed99435efa442848249945b13ca6d78fabb25` (XT2-DAT-1). Its type-4 outer header holds checksum `0x183d5d15` at offset 524. The sum of the one's-complement-decoded bytes after the 532-byte header, modulo 2³², is `0xe7c40f74`; checksum plus that sum is `0x00016c89`, **not zero**. Restricting the sum to the flash span beginning at offset 604 instead gives `0x00015516`. Neither gives a zero-sum rule. The nonzero constants are observations on one stock file, not known vendor seeds.

The [public FujiHack patcher at `0e81431`](https://github.com/fujihack/patcher/blob/0e81431c32f2fc908d9626d255e1d758ebfe8a79/patcher.js#L400-L424) updates this header field by the negative change in the sum of decoded injected bytes. It is GPL-3.0; no implementation code was copied. This supports a **candidate delta relation**, anchored to an unchanged, hash-verified stock file:

`candidate_checksum = stock_checksum + sum(stock_decoded_payload) - sum(candidate_decoded_payload) (mod 2³²)`.

`tools.xt2_fw.dat_integrity` checks that relation read-only, requires the stock size and SHA-256, requires the candidate size and every outer-header byte other than checksum to match, and emits only checksums, a changed-byte count and evidence labels. It does not create a candidate. On the verified original compared with itself it reports zero changed bytes, `delta_relation: match`, and `stock_additive_invariant: 0x00016c89`. The same-file result confirms the tool's parsing and stock identity only; it cannot independently validate the vendor's rule. Authored fixtures show a matching one-byte delta, a wrong checksum, a changed outer header and a bad stock digest.

**Limit:** compensating payload changes can leave an additive sum unchanged. A synthetic two-byte fixture proves the comparator can report `match` for altered bytes. Its result must never be treated as proof of byte integrity or installability. An exact vendor check, any signature/authentication gate, the treatment of inner metadata and physical acceptance remain unresolved. Keep whole-file hashes, changed-byte inventories and independent review as separate gates for future offline candidates.

Reproduce without writing firmware:

```sh
python -B -m tools.xt2_fw.dat_integrity /private/original/FWUP0010.DAT /private/candidate/FWUP0010.DAT
python -B -m pytest -q tests/test_xt2_dat_integrity.py tests/test_xt2_dat_inventory.py
python -B -m tools.doc_check
```

No camera, USB, profile import or firmware installation was attempted.
