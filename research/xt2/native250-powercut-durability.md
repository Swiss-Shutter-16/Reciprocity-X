# W10 · X-T2 4.41 virtual-media bank-save durability

Follow-up: W14 binding and repeated cuts
tested fallback on the exact final candidate. The engineering checklist
links the separate W18 cold recall and open physical checks.

The first verified W9 cut with both C1 values intact was **+1,229,204,000 guest instructions** from confirmation. The 32 independent ordinary-route cold boots yielded 11 old, 16 mixed or corrupt, and five new outcomes. All reached stock REC. The uninterrupted W9 baseline recovered the non-neutral stock Film Simulation value and extension row for all seven banks. The tested saves programmed NOR and updated the SD file without issuing a NOR erase.

This experiment uses the W3/B2 strict cold replay and the W9 Reset ZIP, offline and nondeployable. The application boots from ROM in strict exact mode with quantum 100 and refusal continuation disabled. Modeled body controls drive the stock bank editor, confirmation and recall. The W3 fixture supplies bounded volatile creative inputs. The sharpness follow-up adds a separate volatile stock key so that a FujiMod WB or effect restore cannot count as stock durability.

| Input | SHA-256 |
| --- | --- |
| W9 Reset ZIP | `1424ba21cc5c3b00e553de02ce6f7a84e624c2eb6728d91eb8b4d2eaa070da8f` |
| W9 Reset ELF | `1ec6f3f5b164867d13de0c21680d70d4bc0c7b7bb10b34abf8bd04d6d7d11b3e` |
| W9 virtual input card | `41e5db4952af8979e58a2adcacd3daf21894e81c4305e0c943b3f8f7db2ed5a6` |
| Native emulator extension | `292cf28f031fc808c33d71fbd065826e176dd6d9a5081842b80995df336bc071` |
| Reference ROM | `632445259ac679bf36281ea3f707b127759e0802bd507ba2b8d5b926492fd59f` |
| Stock 4.41 DAT | `dd02ec5a862cf0e6f03a519a600ed99435efa442848249945b13ca6d78fabb25` |

The retained emulator reference is `ab87161d04c82a9fffdeadb9bbb68425b46abda3` with its FujiMod checkout at `6241f01d4dc349b816f608b46ae36ee56d286521`. The retargeted card preserves the W3 FAT layout, recipes and settings fixture while replacing `FFBOOT.BIN` with the hash-verified W9 bytes. The modified payload is never applied to a physical medium.

The pinned stock ELF SHA-256 is `cd8a2925dc880d947a0b09de411df16b8facb827e9a58bbf51c243f20021dcee`. The input-anchor check passed for the native sharpness byte `0x0119f2c5` and stock setter `0x00bfbce8`. Its log SHA-256 is `b6b49bd0b5c818c4ca009913713c7316bd5e5be62118a728cae89205fe991ffd`. The follow-up fixture assigns non-neutral live sharpness keys before opening the editor and challenges recall with neutral key 4.

## Persistence semantics

- NOR aperture stores enter a volatile page buffer. The modeled device schedules the array operation and applies the whole erase or buffered program at its deadline. The X-T2 catalog uses synthetic 4,096-tick erase and 512-tick page-program latencies, 256-byte pages and a borrowed Micron identity. The device admits 4 KiB and 64 KiB erases and programs by bitwise AND. Pending programs and erases are discarded at a cut. The model supplies no partial program within a submitted operation, torn erase, wear, analog brownout or residual charge.
- SD uses the X-T2 host model with a 4,800-tick base transfer setting. The backing sparse sector map is updated at each modeled PIO sector or SDMA chunk transfer. Earlier chunks can survive interruption of a later chunk. The cut drops controller requests, FIFO contents and guest RAM. The model supplies no torn sector within one backing update, card-internal write cache, flash translation layer or guarantees about actual card flush behavior. FAT metadata and file bytes can take separate writes.
- Each sample exports committed NOR overlay bytes and current SD backing sectors without advancing virtual time. A cold probe starts a separate board from those two media images and does not restore running RAM or device state. The results apply to this model and fixture.

## Initial C1 pilot

The confirm sweep exported 99 distinct instruction offsets covering 0 through 525,000,000 instructions after the confirm press. At tick 2,734,599,703 the W9 hook received `[8, 0, 0]`. Both backing-media hashes and the C1 stock RAM record hash stayed identical from the first sample to the last. The SD revision was 52,227, and no NOR work was observed in this interval. The pilot used the W3 WB and extension values and did not distinguish an old and new stock record. The generic FAT reader rejected the W3 image's long-name structure, so pilot receipt row fields are unverified. The follow-up uses the pinned W3 short-name reader and includes the post-confirm Back inputs.

| Pilot observation | Result |
| --- | --- |
| Executed cut exports | 99 |
| Committed NOR SHA-256 at all samples | `909e1e56a09a632d55dfa9b237c49c0720524a0e4a0971b739f8da5ca352f5b7` |
| Committed SD SHA-256 at all samples | `41e5db4952af8979e58a2adcacd3daf21894e81c4305e0c943b3f8f7db2ed5a6` |
| Pilot export log SHA-256 | `bad73cddd3be3e1087dcaf86c5abe5dad3f928e488b973b855b348f5ecd5fd5d` |
| Pilot cut hashes CSV SHA-256 | `e5a55ad06c6b92690bead41fd86ca45d35a96a54700e1eabbcf21e69c3ac1af4` |

The first pre-confirm export independently cold-booted to REC. The C1 stock record matched the pre-confirm RAM digest `a50c66e485dcb400df22866fb3d6cc822356cc55a182a5e1505ac0f0bf524857`. The reference card and cold-published C1 extension row were both empty. Native menu recall reached the stock copier and read back sharpness key 4. All 54 recipes published and settings restored successfully, so this case did not exercise settings unavailability. Its cold log SHA-256 is `81362be63266b4b65bbed45c364ef542076e3374d68649dbaef3a8451ec2a889`.

The focused W9 host bank-copy suite passed all three tests. The suite covers the unavailable settings guard, including loss of readiness during the stock copy, with host substitutions. Its results do not establish what the full cold replay does with mismatched but readable media.

## Settled W3-path save

The W9 save completed for all seven slots, and all seven RAM extension rows matched `SETTINGS.JSN` on the settled virtual SD. The original W3 inputs did not supply a distinct stock sharpness key. This run's saved NOR was byte-identical to W3's A2 saved NOR, so matching W3 creative values alone cannot establish a new stock record.

The saved W9 NOR and SD cold-booted to REC. The reader and native menu recall verified all seven extension rows and all 119 challenged fields. Every stock record cold-read as `a50c66e485dcb400df22866fb3d6cc822356cc55a182a5e1505ac0f0bf524857` and all seven recalls read native sharpness key 4. Records C2–C7 differed from their initial cold state. The settled W3-path baseline did not challenge a non-neutral native value.

| Bank | Cold SD row and extension recall | Cold stock record relative to old input | Non-neutral stock check |
| --- | --- | --- | --- |
| C1 | PASS, 17/17 | Same | Unverified |
| C2 | PASS, 17/17 | Changed | Unverified |
| C3 | PASS, 17/17 | Changed | Unverified |
| C4 | PASS, 17/17 | Changed | Unverified |
| C5 | PASS, 17/17 | Changed | Unverified |
| C6 | PASS, 17/17 | Changed | Unverified |
| C7 | PASS, 17/17 | Changed | Unverified |

| Settled W9 artifact | SHA-256 |
| --- | --- |
| Save log | `5f0662d6da777fb68a59f9f5b1564fe790229a1982ad387a2c19ce04982eef2e` |
| Cold recall log | `f6baaf07f1c9311c3b80571623782cfc7e60493643fbe87817b4eb8877e4bb7c` |
| Per-bank results JSONL | `60ce3e00ad1720040264c75194d70092264c75ac7edbc1b30d9918965641dc6b` |
| Virtual NOR | `b32f735fdc4ac6acf9bba569a857c7802585c40fe3acca5859c8b583045f590d` |
| Virtual SD | `188776ee09457f0bc256e714dbce8977c3a264e02f4e4fba2a0540d821cd3b43` |
| SETTINGS.JSN | `771828701e4d4b3765648a7d59ab4a69ca46d84cff9c0fafc052ad169ba01f3e` |

## Extended C1 sweep

The sharpness test attempted key 8. The editor reported 8 before Save Current Settings, then reverted to 4 during staging. The `0x00bbc758` stock bank-finish callback ran for C1 with record pointer `0x011937c0` at virtual tick 2,734,600,121. Its C1 record did not change and this fixture produced no modeled NOR erase or program in the entire interval. This is an input-qualification failure for the C1 stock mutation.

The 214 exported cut points spanned 0 to 1,650,000,000 instructions from confirmation, including the three Back inputs. The stock NOR was unchanged at every cut. The SD split into two distinct images. The first observed new extension row, `[18977488, 2167450, 5652]`, was bracketed by offsets 1,225,000,000 and 1,235,000,000 instructions, or virtual ticks 3,184,737,280 and 3,187,655,410. It persisted through the remaining samples. This brackets the SD change alone.

| Captured persistence state | Cuts | Observed model state |
| --- | --- | --- |
| Original NOR and original SD | 171 | C1 stock RAM record and both backing media matched their pre-confirm identities. |
| Original NOR and updated SD | 43 | C1 stock RAM record and NOR remained the same. The SD contained the new C1 extension row. |

| Sweep artifact | SHA-256 |
| --- | --- |
| Extended sweep log | `9f845c43a7cbc720a7960c89f8aa6585d624996a58ce3af4a200f9597c294cd3` |
| Sweep summary | `fd87176868b9f52caf8c7addb6d4ef02640ede7294a3358768b56d4ee61e76af` |
| Per-cut receipt CSV before cold classification | `26cb007d6827406eb22b186542e53fc5901e103fe99e76ee7cb134ed4322c1a3` |
| Post-write SD | `690073be38dff94641847b242de1e608891f177d7d3c75694cdd8e0a86fd8afc` |
| Per-cut CSV with matched cold controls | `b0295dbc9ba692e8fa8f9ca4509d8f38e6537e10b6974ffbb9820e442a9de06f` |

The first post-write cut was cold-booted with the original NOR. It reached REC and matched the pre-confirm C1 stock hash and native sharpness key 4. The SD and loaded C1 extension row both held the new values. Native recall applied Clarity −4, WB +1/−1 and halation strength 2. This confirms that a readable newer extension row is admitted alongside the unchanged stock record. It does not establish a failed stock commit because the sharpness input did not survive staging. The post-write cold log SHA-256 is `85565cbb0b9f039f3dc84dc51b88a6f3d48b7aaf90559be23efd235856bc0e4e`.

## C1 native Film Simulation save

The modeled stock editor changed Film Simulation from native key 0 to key 3 after staging Save Current Settings. This produced a distinct C1 stock record hash `36355672d1f8888d5b4f976d2120b0e8cd013aae065d3dfc507d8c9032d981f6`. The exact record bytes were found in the programmed NOR at `0x03e21104` and `0x03e21204`. The changed stock choice and W9 extension row were submitted through the same confirmation input.

The run exported 227 cut points and 15 distinct virtual-media pairs. The event log recorded 16 completed 256-byte NOR programs and no erase in this initially erased region. The dense sweep sampled an aperture page buffer and the pending program before the first array commit. It also sampled a FAT read failure before the complete settings row became visible. These are committed-media observations unless a cold recovery row is cited.

| Observation | Instruction offset from confirm | Absolute virtual tick |
| --- | ---: | ---: |
| First observed volatile C1 stock-record change | 5,000,000 | 2,968,841,037 |
| Observed volatile page buffer | 6,985,000 | 2,969,252,290 |
| Observed pending NOR program | 6,991,000 | 2,969,253,042 |
| First observed programmed backing NOR | 6,995,000 | 2,969,253,542 |
| First observed final NOR image with original SD | 18,000,000 | 2,971,752,376 |
| First observed FAT read failure | 1,228,132,000 | 3,411,107,009 |
| Last sampled old extension row before the new row | 1,229,192,000 | 3,411,412,015 |
| First observed new extension row with final NOR | 1,229,204,000 | 3,411,423,416 |

| Native-film campaign artifact | SHA-256 |
| --- | --- |
| Export log | `10a9d65208e36a494b439c3be5b88e399dd92f463bc626ea2bfc0f3da6c8a7a4` |
| Export summary | `90f6784e10337be08d643712b881b5845efe6f8689af3268e6ef87b8bdd367bb` |
| Per-cut CSV before cold classification | `b924529cc44e38316cd4978622d94543ea1373919cda0a4e242bf2d85c72b0ef` |
| Final virtual NOR | `fe6f74af7b40a906219e39d14bafa95caac1fcdc22bc089074f02b755ea72c76` |
| Final virtual SD | `b1ccdca253bd2b10e39d32b2d154e19b665731ea34cc2f19e89c976e6e29092e` |

For the cut matrix, the W3 ordinary route cold-boots unmodified stock from each captured NOR and SD with the FujiMod loader chord released. At REC it reads the native C1 record and parses the attached SD file with the pinned W3 FAT reader. Separate W9 cold probes use the loader chord and read the published guest row and native recall behavior. The ordinary route independently recovered the new stock C1 record with the old C1 extension row at offset 18,000,000.

### Verified W9 cold controls and timing

| Cut offset | Cold classification | Native and extension readback | Cold log SHA-256 |
| ---: | --- | --- | --- |
| 18,000,000 | Mixed | Film key 3 recovered from NOR. The original SD row loaded as empty. Recall kept Clarity and halation neutral and did not apply extension WB. The settings section was loaded, so this was not the unavailable-settings path. | `54427e5ddac82eb814acede094a49cc9ad2ff748aea8b9ee01a4a81caed520f7` |
| 1,228,132,000 | Mixed or corrupt | The W3 FAT reader rejected unequal FAT copies. W9 booted and published an empty C1 extension row. The settings section reported loaded and recall kept Film key 3, neutral Clarity and neutral halation. | `ed7c50557e902a02b71b106729dc3986cd7412d6b9b0b6fe988017e8d319b38d0` |
| 1,229,192,000 | Mixed | The C1 stock record recovered the new value. The SD and published C1 rows were still empty after cold boot. | `71b3ae0f528a823596984f7c560ed684bb4d066df8ff323d725824ece60358b2` |
| 1,229,204,000 | New values intact | Film key 3 and the new card row survived. The published row matched the card. Recall restored Clarity −4, WB +1/−1 and halation strength 2. | `6a678383301a32372dde9e7d7e12843b0ee021af3998812216239951825826b2` |

The first verified W9 cut with both values intact is **+1,229,204,000 guest instructions**. The W9 cold boot at +1,229,192,000 still loaded the old extension row, giving a 12,000-instruction bracket. Later exports through +1,650,000,000 retained the same NOR and SD hashes. The last cold read of the old stock record was +17,000,000, and the first cold read of the new stock record was +18,000,000. The sampled mixed/corrupt window is bounded by **1,211,192,000 to 1,212,204,000 instructions** (439,659,639 to 439,934,469 virtual ticks). This experiment does not identify an in-firmware signal that a `SAVED` indicator could consume.

At +10,000,000 the complete new record bytes were already present in the NOR image, yet the stock cold boot still recovered the old record. This delayed recovery compared with the array bytes is why a program-completion witness or a RAM comparison alone gives an early durability boundary.

## C1 independently cold-booted cut matrix

The 32 ordinary-route cold replays covered all 15 media pairs. All reached stock REC. There were 11 old values intact, 16 mixed or corrupt, and five new values intact. The full per-cut CSV (`analysis-output/w10/native-film-ordinary-final.csv`) records input and replay SHA-256 values and includes the remaining 195 exports as unrun. Its SHA-256 is `9eefb3feb79f6f1d9aa03f41fe0c4127272245df857526710797577007a18a3b`. No separate boot is inferred for those 195 points.

| Cut offset | Virtual tick | Cold outcome | Cut receipt SHA-256 prefix |
| ---: | ---: | --- | --- |
| 0 | 2,966,914,948 | old values intact | `f6672cd27471` |
| 6,985,000 | 2,969,252,290 | old values intact | `6b2c2377feef` |
| 6,991,000 | 2,969,253,042 | old values intact | `7c4dd6ab3bd6` |
| 6,995,000 | 2,969,253,542 | old values intact | `0fd4a66504fd` |
| 9,000,000 | 2,969,693,835 | old values intact | `c9ac755e0d50` |
| 10,000,000 | 2,969,938,668 | old values intact | `5f5c435e6905` |
| 11,000,000 | 2,970,139,668 | old values intact | `0da629654445` |
| 13,000,000 | 2,970,580,967 | old values intact | `8d29dbc0fb05` |
| 14,000,000 | 2,970,843,476 | old values intact | `928efc867171` |
| 15,000,000 | 2,971,019,912 | old values intact | `451d5744a8d9` |
| 17,000,000 | 2,971,488,947 | old values intact | `fdb4e368e512` |
| 18,000,000 | 2,971,752,376 | mixed or corrupt | `6eb405dca10b` |
| 36,000,000 | 2,976,173,174 | mixed or corrupt | `bb0cec3c5c1e` |
| 45,000,000 | 2,977,610,760 | mixed or corrupt | `33033c0b3858` |
| 95,000,000 | 2,994,997,755 | mixed or corrupt | `f2b8c3b7d9c0` |
| 185,000,000 | 3,027,143,746 | mixed or corrupt | `580507d7c4d6` |
| 285,000,000 | 3,066,089,097 | mixed or corrupt | `af1039743a5e` |
| 375,000,000 | 3,098,480,574 | mixed or corrupt | `581cec6e8733` |
| 475,000,000 | 3,137,455,767 | mixed or corrupt | `df4e09aaa172` |
| 665,000,000 | 3,209,787,130 | mixed or corrupt | `8ea799af53b6` |
| 835,000,000 | 3,269,284,909 | mixed or corrupt | `e2eca57a62ab` |
| 1,025,000,000 | 3,341,599,119 | mixed or corrupt | `3fd19fb012ca` |
| 1,215,000,000 | 3,408,493,990 | mixed or corrupt | `75a26ff415ee` |
| 1,225,000,000 | 3,410,500,188 | mixed or corrupt | `941f1ed8ba5b` |
| 1,228,056,000 | 3,411,091,158 | mixed or corrupt | `faba1f2c412d` |
| 1,228,132,000 | 3,411,107,009 | mixed or corrupt | `1cc866e95e85` |
| 1,229,036,000 | 3,411,303,823 | mixed or corrupt | `c9e64b16b451` |
| 1,229,204,000 | 3,411,423,416 | new values intact | `9b6b0214d364` |
| 1,325,000,000 | 3,450,895,653 | new values intact | `4bc1d75b7f8d` |
| 1,435,000,000 | 3,496,420,943 | new values intact | `c6aa7dae41e7` |
| 1,545,000,000 | 3,540,499,036 | new values intact | `9394ebc32506` |
| 1,650,000,000 | 3,584,309,275 | new values intact | `097bea707178` |

## C1 re-save on populated NOR and SD

The second native film save started from the settled seven-bank W9 media. The C1 extension row changed from `[18977488, 2167450, 5652]` to `[16881864, 2167450, 5652]`. This run retained 262 cut exports and 18 distinct media pairs. All 16 recorded NOR completions were 256-byte programs at `0x03e27000` through `0x03e27f00`. The save advanced to another erased journal page. An erase did not start in either C1 campaign, so neither campaign crossed an in-progress or completed erase. The re-save log SHA-256 is `e28f702b3d47db53c47955673599d64959e89e5b1337113dcfdc9e4acadacfc5`, and the summary SHA-256 is `7611eb5df99acd118466c00bfb36dd58707a9bf07ed25dac0336179ed8d4d4b5`.

**The unavailable-settings fail-safe did not yield stock-only behavior on every mixed case.** The +17,338,000 cut used the new NOR (`5dd921b20d2f518a3bfb5b670b8734a8e8abbefcfeb53032594ca1bb68d49c92`) and the original seeded SD. On a fresh W9 cold boot, the stock record and recalled Film Simulation were new, while the section reported loaded and applied the old C1 row from the SD. Recall reproduced old Clarity −4, WB +1/−1 and halation strength 2. The old settings were readable, so the unavailable-settings guard did not apply. The cold log SHA-256 is `5fed3f7d913dc96a45014b04546d4f0daef4d33a37fd87c17720b5025329cb8a`.

## Seven-bank native stock baseline

From the settled seven-bank W9 image, the stock editor changed Film Simulation from native key 0 to key 3 in C1–C7 and saved each bank with a non-neutral extension row. This sequence completed 112 256-byte NOR programs across `0x03e27000`–`0x03e2dfff` and issued no erase. The missing erase-cut stage is an actual stock bank save that schedules an erase in the tested journal state. No synthetic erase was inserted.

The saved NOR and SD independently cold-booted the W9 image. All seven stock record hashes matched their pre-restart saved records. For every bank the live film key was challenged with key 0, then the selection restored key 3. Every loaded extension row matched the saved SD row. The native matrix reused the WB pair across banks, so C2–C7 each had two matching WB observations that were already equal to the saved values at the time of recall. The earlier W3-path baseline changed the WB pair per bank and independently passed those challenges.

| Bank | Stock Film Simulation | Published extension row | Challenged extension fields |
| --- | --- | --- | --- |
| C1 | PASS, key 3 | PASS | 17/17 |
| C2 | PASS, key 3 | PASS | 15/15, two WB fields unchallenged |
| C3 | PASS, key 3 | PASS | 15/15, two WB fields unchallenged |
| C4 | PASS, key 3 | PASS | 15/15, two WB fields unchallenged |
| C5 | PASS, key 3 | PASS | 15/15, two WB fields unchallenged |
| C6 | PASS, key 3 | PASS | 15/15, two WB fields unchallenged |
| C7 | PASS, key 3 | PASS | 15/15, two WB fields unchallenged |

| Seven-bank save artifact | SHA-256 |
| --- | --- |
| Save log | `d155050072a99f8218ecb638ad9516f711459705208d6a79d3f4d3231a4b544a` |
| Cold recall log | `64dacede4f14129fd5ffd337e96ee8891d2bd4acbd9d109920f199f40da90ab3` |
| Per-bank results JSONL | `f751576470226f9584325373a6549ab20c478ac4c173642dbf19c45e90404f99` |
| Virtual NOR | `1cd12ba4b51cde4ac0d7189927cfa0c2d867bbc679a60cbbca2ccfebe840709d` |
| Virtual SD | `94b1e99c2ac46fab0383d79b6c03dce8fe947835f30a997d1906f983d32efec5` |
| SETTINGS.JSN | `57f0c1c97720719369856ff3c79c979c78fd20fb7572ae0fcf6839ebbb97455e` |

## Reproduction

From `analysis-output/w10` in Ubuntu-24.04, use the retained W3 files, W9 build and pinned emulator locally. Use fresh output names for each run.

```sh
python3 -B prepare.py
python3 -B instrument.py
bash run.sh save check-save
bash run.sh recall check-recall check-save/retained
python3 -B score_baseline.py check-save check-recall > check-baseline.jsonl
STOCK_SENTINEL=1 bash run.sh cut check-sharpness-cuts
STOCK_SENTINEL=1 bash run.sh probe check-post-write check-sharpness-cuts/retained/cut-1235000000
python3 -B assess.py check-sharpness-cuts --csv check-cut-receipts.csv
NATIVE_FILM=1 EXTRA_CUTS=native-windows.json bash run.sh cut check-native-film
python3 -B assess.py check-native-film --ordinary --replay selected --jobs 2 --csv check-native-film-stock.csv
python3 -B assess.py check-native-film --jobs 2 --offset 18000000 --offset 1229204000
NATIVE_FILM=1 BANK_UPDATE=1 EXTRA_CUTS=erase-windows.json bash run.sh cut check-seeded check-save/retained
python3 -B assess.py check-seeded --jobs 1 --offset 17338000
CUT_READBACK_ONLY=1 bash run.sh probe check-before-dual check-native-film/retained/cut-1229192000
NATIVE_FILM=1 BANK_UPDATE=1 FAST_BASELINE=1 bash run.sh save check-native-matrix check-save/retained
bash run.sh recall check-native-matrix-cold check-native-matrix/retained
python3 -B score_baseline.py check-native-matrix check-native-matrix-cold > check-native-matrix.jsonl
```

Outputs live under ignored `analysis-output/w10`. Every cut has its instruction and virtual tick, media hashes and its own `restart.json` receipt. The stock observation is the 256-byte bank record at `0x011937c0 + 256 × slot`, read independently of the on-card `cN/tN/eN` row and cold-published FujiMod row. The whole-record hash is also compared with the power-on and settled save controls. Recalled extension behavior is checked through the modeled menu. Physical flash behavior is outside this evidence.
