# Local Color-sweep source check (CDXQ-9)

**Evidence:** offline authored JPEG/measurement fixtures only. No owner Color sweep, X-T2 runtime or camera operation was used. OI-XT2-CAL remains an optional source-capture dependency.

`tools.xt2_color_capture_adapter` connects the existing `expeedx.filmsim-measure/1` output shape to the strict seven-frame `nikonmod.xt2-color-sweep/1` input from CDXQ-8. The measurement JSON and seven source JPEGs stay in private custody. A separate source map names each Color step (-2..+4), measurement-frame key, local JPEG path, expected file byte count and expected SHA-256. Paths relative to the source map resolve from its directory. For each frame, the adapter reads at most 64 MiB, checks the byte count and digest, verifies a decodable JPEG with the measured pixel dimensions, then copies only A1..C6 patch RGB. It rejects missing or repeated steps, frames and paths, corrupt JPEGs and malformed patch data. Input JSON is bounded to 1 MiB for measurements and 32 KiB for the map.

The private source map has this shape (replace placeholders locally; never commit it):

```json
{"schema":"nikonmod.xt2-color-source-map/1","frames":[
  {"step":-2,"measurement_key":"FRAME0.JPG","jpeg_path":"FRAME0.JPG","jpeg_byte_count":12345,"jpeg_sha256":"<64 lowercase hex digits>"}
]}
```

Supply all seven distinct steps. Run `python -B -m tools.xt2_color_capture_adapter MEASUREMENTS.json SOURCE-MAP.json > COLOR-SWEEP.json`. The manifest goes to stdout; a path-free receipt goes to stderr with hashes of the two JSON inputs, verified JPEG hashes, byte counts and pixel dimensions. Send the resulting private manifest to `tools.xt2_color_response` or pass it as `--color-response` to `tools.fujimod_recipe_editor suggest`.

**Limit:** hashing and decoding verify the local image bytes and their declared identities; they do not independently reproduce the supplied patch extraction, prove that the labels match camera Color settings, establish scene transfer, or validate X-T2 behavior. The optional owner capture remains necessary for measured Color response. The authored tests establish offline rejection and privacy of emitted data only.
