# Opt-in FujiMod Color response (CDXQ-8)

**Evidence:** authored fixtures and offline code only. No owner Color sweep, FujiMod runtime or camera operation was used. OI-XT2-CAL remains the optional capture dependency.

The reference-chart analysis defines chroma as CIE Lab `sqrt(a²+b²)` from sRGB patch RGB. For each of the 18 chromatic ColorChecker patches A1..C6, this tool divides the chroma at a Color step by the same patch at Color 0, using 1.0 when baseline chroma is at most 1. It averages those 18 ratios, matching the metric in `reference-capture/analyze_filmsims.py`. The response is relative to one fixed Provia scene; it is not a measured mapping for other scenes or film simulations.

`tools/xt2_color_response.py` reads a bounded JSON object with exactly `schema: "nikonmod.xt2-color-sweep/1"`, `film_simulation: "PROVIA/Std"`, and seven `frames`. Each frame has `step` in `[-2,-1,0,1,2,3,4]`, a declared lowercase 64-character `jpeg_sha256`, and `patches` containing the 18 keys A1..C6, each with a three-number sRGB value in `[0,255]`. Steps and frame hashes must be distinct. Keep this patch manifest and original frames in approved private custody; the tool's output contains only ratios and hashes. JPEG hashes are holder declarations unless the files are independently checked.

```sh
python -B -m tools.xt2_color_response COLOR-SWEEP.json --target-ratio 1.15
python -B -m tools.fujimod_recipe_editor suggest Velvia --color-response COLOR-SWEEP.json
```

The standalone command selects the nearest **captured** step with a deterministic tie toward zero and reports the target residual, source-manifest SHA-256 and whether the target lies outside the measured response range. The recipe editor's opt-in uses the target film simulation's existing fingerprint ratio against Provia; it requires a Provia base and leaves the modeled Color default unchanged when the option is absent. It does not extrapolate Color `-4` or `-3`. The selected step is still a candidate: chart lighting, exposure, patch measurement, target fingerprint transfer and FujiMod behavior require later owner evidence.
