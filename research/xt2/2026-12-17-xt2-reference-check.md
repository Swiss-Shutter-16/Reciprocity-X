# X-T2 LOAD-169 · Bind pre-edit receipts to preserved files

The [two-cluster replay](2026-12-17-xt2-host-chain.md) uses a synthetic
directory entry. Its declared length matches the [RAM reference](2026-12-17-xt2-placement.md).
To distinguish that artifact from a supplied card file, verify the actual
private files alongside their receipts before interpreting any size match.

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| Original X-T2 4.41 DAT | 53,543,964 | `dd02ec5a862cf0e6f03a519a600ed99435efa442848249945b13ca6d78fabb25` |
| stock-header-reference.bin | 2,048 | `b1e52216d083b43b430b2abcb880ebf72ca055c0ff9623d23bc03bddcb539351` |
| stock-ram-preedit.bin | 46,505,984 | `2b134fc457ae9f6957dca509ee7e2fb5ed2ba8aecfbe906bc595976f8d798179` |

Use Python 3.11+ and the private outputs of the stock baseline.
Supply the reference directory containing both named files. Keep the files
and original receipts local. For this replay the image-set receipt SHA-256
was `ea0595479c2ec49de6d299b39e00b80e1cb52e6f63886964ee7c27d948882a90`.
Both saved pre-edit receipts were byte-identical with SHA-256
`f2f773032be1ebbfd7b853a32524c4f69be96387ae79ce3e55ba7c9f5c7ad77e`.
They count as one receipt.

```sh
set -eo pipefail
python -B -m tools.xt2_fw.evidence_check \
  --firmware-sha256 dd02ec5a862cf0e6f03a519a600ed99435efa442848249945b13ca6d78fabb25 \
  --verify-preedit "$DAT" "$REFERENCE_DIR" "$IMAGE_SET_JSON" "$PREEDIT_JSON" | sha256sum
python -B -m pytest -q tests/test_xt2_evidence_check.py
```

Sorted JSON with newline matched
`0ffdbc55eb60e2920f65c146a1cec20d3c78bb3dbd1e4c39ae28923bd0a9f110`.
All eight focused tests passed. Without the optional argument the tool
continues to check receipt consistency only. Both modes reject conflicting
firmware identities. File verification requires the pinned sizes and digests,
ten regions, nine images and all five declared RAM edits left unapplied.

The result identifies these files only. It cannot authenticate the source
of a card or establish delivery, execution, recovery or physical acceptance.
An independently sourced, documented stock medium or supported reset fixture
remains necessary. Do not promote these RAM bytes to a boot file.
