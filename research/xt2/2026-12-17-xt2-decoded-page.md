# X-T2 LOAD-112 · Primary calls after guest initialization

Use main 5e3d43cb3c6e304f151011ae9af27680d64814eb plus this change.
Append `--decoded-page` before the pipe in the [LOAD-111 private
replay](2026-12-17-xt2-primary-store.md). Four schedules, Unicorn
2.1.4, sorted JSON with newline, SHA-256
`9dc54aa3907490ef232c2e2596d6a2b929e32de65ea398fb1e20146aa8281996`.
LOAD-9 environment, `python -B -m pytest -q tests/test_xt2_*.py`
passed 1,122 tests and 259 subtests with one dependency warning.

## Visibility and observations

Recheck the decoded image, guest region and retained PL330 completion
registers. Execute pages 0xc73000, 0xc56000, 0xc55000 and 0xcf4000.
Keep the peer held and the pending byte guard active. As in
[LOAD-102](2026-12-17-xt2-app-resume.md), assume the completed controller
fill is visible. Allow exactly two additional initial zero words.
At 0xcf1dfc the primary reads 0x1000168 and at 0xc56208 it reads
0x1000164. Other data on the new page requires guest store history.

Clock offset 0x24 reads zero at start 762 and receives one at start
778. All schedules agree on 1,156 starts, 445 observed accesses and
224 checked reads in the guarded data model. No new timer sample.
The primary stops at 0xcf46bc on an unmapped word read of 0x10ae7cc.
Establish its producer and visibility before continuing. These results
establish neither physical coherence nor an integrated custom entry.
