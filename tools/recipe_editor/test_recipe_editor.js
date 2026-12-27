#!/usr/bin/env node
// Offline tests for the logic block of recipe_editor.html (no browser, no network).
//   node test_recipe_editor.js [--samples DIR] [--zip-out FILE]
// With --samples (or RECIPE_SAMPLES) it round-trips every *.JSN there byte for byte. Without it that part is reported UNRUN.
'use strict';
const fs = require('fs'), path = require('path'), vm = require('vm'), assert = require('assert');
const html = fs.readFileSync(path.join(__dirname, 'recipe_editor.html'), 'utf8');
const m = html.match(/\/\*LOGIC-BEGIN\*\/([\s\S]*?)\/\*LOGIC-END\*\//);
assert(m, 'logic block not found');
const RE = new vm.Script(m[1] + '\nRE;').runInContext(vm.createContext({ TextEncoder, TextDecoder, Uint8Array, Uint32Array, JSON, Math, Number, Object, String, Set, isFinite }));
const args = process.argv.slice(2); const opt = (k) => { const i = args.indexOf(k); return i >= 0 ? args[i + 1] : undefined; };
const samples = opt('--samples') || process.env.RECIPE_SAMPLES; const zipOut = opt('--zip-out');
let passed = 0; const ok = (c, msg) => { assert(c, msg); passed++; };
const enc = new TextEncoder(), dec = new TextDecoder();

// ---- synthetic checks (always run) ----
const t = RE.newRecipe('Test');
const t0 = RE.serialize(t);
ok(t0.endsWith('}\n') && t0.startsWith('{\n  "protected": false'), 'serialize shape');
ok(RE.validate(t, 'TEST.JSN', ['TEST.JSN']).filter(x => x.level === 'error').length === 0, 'new recipe has no errors');
// same-value edits do not change bytes
for (const f of RE.FIELDS) { const v = RE.getPath(t, f); if (v !== undefined && f.kind !== 'luma') ok(RE.serialize(RE.setField(t, f, v)) === t0, 'idempotent ' + f.key); }
// kelvin goes right after white_balance, grain keys after dynamic_range, clarity after high_iso_nr
let o = RE.setField(t, RE.fieldOf('white_balance'), 'kelvin'); o = RE.setField(o, RE.fieldOf('wb_kelvin'), 5600);
let keys = Object.keys(o); ok(keys.indexOf('wb_kelvin') === keys.indexOf('white_balance') + 1, 'kelvin placement');
o = RE.setField(o, RE.fieldOf('grain_roughness'), 'weak'); o = RE.setField(o, RE.fieldOf('grain_size'), 'small');
keys = Object.keys(o); ok(keys.indexOf('grain_roughness') === keys.indexOf('dynamic_range') + 1 && keys[keys.indexOf('grain_roughness') + 1] === 'grain_size', 'grain placement');
o = RE.setField(o, RE.fieldOf('clarity'), -3); keys = Object.keys(o); ok(keys[keys.indexOf('high_iso_nr') + 1] === 'clarity', 'clarity placement');
o = RE.stepField(o, RE.fieldOf('stock_choices'), 1); ok(RE.isLumaOff(o) && Object.keys(o).indexOf('stock_choices') < Object.keys(o).indexOf('high_iso_nr'), 'luma toggle + order');
o = RE.stepField(o, RE.fieldOf('stock_choices'), -1); ok(o.stock_choices === undefined, 'luma off removes key');
// custom stock_choices survive the LUMA toggle
{ const base = RE.setKey(RE.newRecipe('x'), 'stock_choices', { values: [{ setting: 'af_mode', value: 'x' }], extra: 1 });
  const on = RE.stepField(base, RE.fieldOf('stock_choices'), 1);
  ok(RE.isLumaOff(on) && on.stock_choices.values.length === 2 && on.stock_choices.extra === 1 && on.stock_choices.values[0].setting === 'af_mode', 'luma on keeps others');
  const off = RE.stepField(on, RE.fieldOf('stock_choices'), -1);
  ok(JSON.stringify(off) === JSON.stringify(base), 'luma off restores the original');
  const weird = RE.setKey(RE.newRecipe('x'), 'stock_choices', 'nope'); ok(RE.stepField(weird, RE.fieldOf('stock_choices'), 1) === weird, 'unknown shape untouched'); }
ok(JSON.stringify(Object.keys(o).filter(k => RE.CANON.includes(k))) === JSON.stringify(RE.CANON.filter(k => k in o)), 'all keys in canonical order');
// clamping
const hi = RE.fieldOf('highlight'), nr = RE.fieldOf('high_iso_nr');
ok(RE.clampField(hi, 9) === 2 && RE.clampField(hi, -9) === -2 && RE.clampField(hi, 0.3) === 0.5 && RE.clampField(hi, 1.24) === 1, 'half-step clamp');
let h = RE.newRecipe('x'); for (let i = 0; i < 20; i++) h = RE.stepField(h, hi, 1); ok(h.highlight === 2, 'step clamps at +2');
for (let i = 0; i < 20; i++) h = RE.stepField(h, nr, 1); ok(h.high_iso_nr === 2, 'NR clamps at +2'); for (let i = 0; i < 20; i++) h = RE.stepField(h, nr, -1); ok(h.high_iso_nr === -2, 'NR clamps at -2');
// validation catches
const bad = (mut, key, level) => { const x = RE.validate(mut, 'A.JSN', ['A.JSN']); ok(x.some(i => i.key === key && i.level === level), 'expected ' + level + ' for ' + key + ': ' + JSON.stringify(x)); };
bad(Object.assign(RE.newRecipe('x'), { shadow: 3 }), 'shadow', 'error'); bad(Object.assign(RE.newRecipe('x'), { shadow: 0.3 }), 'shadow', 'error');
bad(Object.assign(RE.newRecipe('x'), { high_iso_nr: -4 }), 'high_iso_nr', 'error'); bad(Object.assign(RE.newRecipe('x'), { white_balance: 'kelvin' }), 'wb_kelvin', 'error');
bad(Object.assign(RE.newRecipe('x'), { sharpness: -3 }), 'sharpness', 'warn'); bad(Object.assign(RE.newRecipe('x'), { name: '' }), 'name', 'error');
bad(Object.assign(RE.newRecipe('x'), { v: 2 }), 'v', 'error'); bad(Object.assign(RE.newRecipe('x'), { mystery: 1 }), 'mystery', 'warn');
ok(RE.validate(RE.newRecipe('x'), 'lower.jsn', ['lower.jsn']).some(i => i.key === 'file'), 'file name rule');
ok(RE.validate(RE.newRecipe('x'), 'A.JSN', ['A.JSN', 'a.jsn']).some(i => /Duplicate/.test(i.msg)), 'duplicate file name');
ok(RE.validate(RE.newRecipe('x'), 'A.JSN', Array.from({ length: 73 }, (_, i) => i ? 'F' + i + '.JSN' : 'A.JSN')).some(i => /72/.test(i.msg)), '72 limit');
// file names
ok(RE.fileNameFromName('Kodak Portra 400!') === 'KODAKPOR.JSN' && RE.fileNameOk('A_B-1.JSN') && !RE.fileNameOk('TOOLONGNAME.JSN') && !RE.fileNameOk('abc.JSN') && !RE.fileNameOk('A.TXT'), '8.3 rules');
ok(RE.uniqueFileName('ABC.JSN', ['abc.jsn']) === 'ABC1.JSN', 'unique file name');
// unsupported / invalid input
ok(RE.parseRecipe('{').error && RE.parseRecipe('[]').error && RE.parseRecipe('{"schema_version":2,"name":"x"}').unsupported, 'parse guards');
// zip
const z = RE.makeZip([{ name: 'A.JSN', bytes: enc.encode(t0) }, { name: 'B.JSN', bytes: enc.encode('{}\n') }]);
ok(z[0] === 0x50 && z[1] === 0x4b, 'zip magic'); ok(RE.crc32(enc.encode('123456789')) === 0xCBF43926, 'crc32 check value');
if (zipOut) fs.writeFileSync(zipOut, z);
{ const rec = { file: 'A.JSN', rev: 0, dirty: true }; const snapRev = rec.rev; rec.rev++; // edit during a delayed write
  ok(RE.markSaved(rec, snapRev, 'A.JSN') === false && rec.dirty === true, 'edit during write keeps record dirty');
  const rec2 = { file: 'B.JSN', rev: 3, dirty: true }; ok(RE.markSaved(rec2, 3, 'B.JSN') === true && rec2.dirty === false, 'no edit during write makes record clean'); }
// ---- artifact variant: identical logic, sandbox-safe UI ----
{ const ap = path.join(__dirname, 'recipe_editor_artifact.html'); const ah = fs.readFileSync(ap, 'utf8'); const am = ah.match(/\/\*LOGIC-BEGIN\*\/([\s\S]*?)\/\*LOGIC-END\*\//);
  ok(am && am[1].replace(/\r\n/g, '\n') === m[1].replace(/\r\n/g, '\n'), 'artifact LOGIC block is identical to the standalone file');
  const ui = ah.replace(am[0], '');
  ok(!/(^|[^A-Za-z.])(alert|confirm|prompt)\(/.test(ui), 'artifact UI has no native alert/confirm/prompt');
  ok(!/showSaveFilePicker|showDirectoryPicker|createElement\('a'\)|\.download\s*=|fetch\(|XMLHttpRequest|WebSocket|sendBeacon|https?:\/\//.test(ah.replace(/<meta name="claude:search"[^>]*>/, '')), 'artifact has no picker API, anchor download or network use');
  ok(/<meta name="claude:search" content="[^"]{40,}"/.test(ah) && /<title>[^<]+<\/title>/.test(ah), 'artifact has title and claude:search meta');
  ok(ah.includes('Schema derived offline; not verified on camera.') && /not endorsed by Fujifilm or the FujiMod authors/.test(ah), 'artifact keeps the offline banner and unofficial note');
  ok(/claude\.use\('downloads'\)/.test(ah) && ah.includes('Downloads not available here'), 'artifact uses the downloads capability and has a fallback message'); }
console.log('synthetic checks passed: ' + passed);

// ---- sample round trip ----
if (!samples) { console.log('SAMPLES UNRUN (no --samples / RECIPE_SAMPLES)'); process.exit(0); }
const files = fs.readdirSync(samples).filter(f => /\.JSN$/.test(f)).sort();
let infos = 0, same = 0, nameOk = 0, errs = 0, warns = 0, order = 0, noop = 0, unsupported = 0; const diff = [];
for (const f of files) {
  const raw = fs.readFileSync(path.join(samples, f)); const text = dec.decode(raw); const p = RE.parseRecipe(text);
  if (p.unsupported) { unsupported++; continue; }
  const back = enc.encode(RE.serialize(p.obj)); if (Buffer.compare(Buffer.from(back), raw) === 0) same++; else diff.push(f);
  if (RE.fileNameOk(f)) nameOk++;
  const keys = Object.keys(p.obj), canon = keys.filter(k => RE.CANON.includes(k)); if (canon.length === keys.length && JSON.stringify(canon) === JSON.stringify(RE.CANON.filter(k => keys.includes(k)))) order++;
  const iss = RE.validate(p.obj, f, files); errs += iss.filter(i => i.level === 'error').length; warns += iss.filter(i => i.level === 'warn').length; infos += iss.filter(i => i.level === 'info').length;
  let o2 = p.obj; for (const fl of RE.FIELDS) { const v = RE.getPath(o2, fl); if (v !== undefined && fl.kind !== 'luma' && fl.kind !== 'text') o2 = RE.setField(o2, fl, v); }
  if (RE.serialize(o2) === text) noop++;
}
console.log(JSON.stringify({ files: files.length, unsupported, byte_identical_roundtrip: same, canonical_key_order: order, no_op_edit_identical: noop, valid_8_3_names: nameOk, validation_errors: errs, validation_warnings: warns, validation_infos: infos, validation_infos: infos, mismatches: diff }));
assert(same === files.length - unsupported, 'round trip mismatches: ' + diff.join(',')); assert(order === same && noop === same && errs === 0, 'sample checks failed');
console.log('SAMPLE ROUND TRIP OK');
