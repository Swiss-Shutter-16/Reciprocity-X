# Native250 f33 • X-T2 4.41 offline

Branch #763. See private hashes, storage, [OCF comparison](native250-streams.md) and earlier input fixtures.

## Input correction

The linked f32 Reset Q handler took 37 as highlight +0.5 and 61 as shadow +0.5. The regular X-T2 input profile uses 37 for shadow −0.5 and 61 for highlight +0.5. The generic Q constants use the other axis assignment. Use the regular profile as the reference, including rear up/down direction. Only the four cases inside the pinned X-T2 q.inc change. No global dial remap. The control rebuild matches Native250. This explains an axis mismatch only. Neither the camera freeze nor its physical key sequence was reproduced.

Raw ID | 36 | 37 | 60 | 61
---|---|---|---|---
Expected change | S +0.5 | S −0.5 | H −0.5 | H +0.5

## Reproduction and scope

Repeat the [build](native250-startup.md) with fresh f33 output and [stream checks](native250-streams.md) for both roles. Follow the private input procedure through the batch and sync loop, omit the old spaced command, then from native94/test run

```sh
set -e
for role in reset preserve; do
  for mode in 1 2; do
    for key in 36 37 60 61; do
      python -B "$OUTPUT/$role/tone_capture250.py" "$mode" "$key" quick
    done
    for probe in cold front leased; do
      python -B "$OUTPUT/$role/tone_capture250.py" "$mode" dials "$probe"
    done
  done
done
```

Python 3.12.3, Unicorn 2.1.4. Fresh checkpoint 68 state.json SHA-256 Reset 29b0e9871bac5c1b695a46450e348ea2e41248b68440f9a12162553b751997fe and Preserve 7032393bf1a665ef0b375ad7a1662067b503548dc5bde9d59cec5d8eb592612f. Same modeled wake and synthetic queue 3 as f32. Direct function inputs downstream of physical dispatch. No camera, real card, pixel rendering or reboot proof.

* 16 Q cases. Synthetic Q entry and focus, linked replacement table, unblocked, non-injected UI state. An adjacent row declines the input. Press, repeat, release and duplicate release return 1/1/1/0 with one change in the effective stock plus fractional readback.
* 16 regular editor cases. Fixed expectations independent of observed focus. Dials 61/61/37 or buttons 2/2/5/3 then OK. Both explicit flush and batched receive reach H +1 and S −0.5 on reopen. Four isolated routing and refusal suites also passed.
* 12 acquisition probes. A closed graphics service with a synthetic lease reproduces error −1 in all four leased cases. Without the lease both visibility variants reach FM_post_work and stop before queue 88 message 0x58016100 length 0. This isolates the fixture conflict at lib/xpp-gl/gl.c lines 978–985. No graphics completion modeled or guard removed.

Both roles passed catalog, receiver, stock stream and composition checks. 2,756 modeled ordered pairs plus 106 custom WB exceptions with separate explicit Auto-copy modeling. No automatic substitution for measured WB. All 54 creative copies decoded, 21 luma requests retained. Separate NR control remains unproven. ZIP CRC and 56 members checked against f32. Only FFBOOT.BIN changed. Zero stack failures, 245 review entries, accepted false.

## Owner checks after clearance only

Hold for independent review, graphics completion, effective WB and NR checks, durable library operations and owner authorization. No physical test requested now.

* D and E. Verify pagination, neutral omissions and manual edits. Compare regular and Q availability at fixed ISO and drive, changing only one of aspect ratio, DR priority, AF area or simulation at a time. Capture a fixed scene at clarity 0/−5/0/+5 with identical exposure and focus.
* F. Record both dial directions and arrows, numbers versus focus, OK/reopen and Back, COPY versus OFF. Compare with the table above.
* G and H. Once storage is cleared, create, rename, duplicate, restore and delete a disposable recipe. Verify persistent recall, untouched C banks, custom WB, AUTO3, dimensions and JPEG/RAF pairs.
* I and J. Compare monochrome and cross-generation recipes, protected preferences and rendering with the baseline. Retain passing shutdown evidence.

The owner's daily recording choice is Ultra Fine JPEG. RAW+Fine is a test setting for collecting paired RAF metadata and in-camera JPEG evidence. In the Ultra Fine acceptance run, select the quality once, apply two recipes with visibly different looks to the same fixed scene, then return to the first recipe. Confirm Ultra Fine after each switch and after reopening the camera. Compare the three original camera JPEGs for the expected differences and the return to the first look. Keep the original files for encoder and metadata checks. Recipe selection must respect the photographer's recording choice in both workflows.
