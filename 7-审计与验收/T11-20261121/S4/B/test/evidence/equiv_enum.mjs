// S4-B tester 自写穷举 v3（修 acc==0 时 fp32 位型构造；补常量扰动分辨力扫描）
const C_DOWN = 0x9E1790, C_SHARED = 0xA80BC3, E = -37;
function bitlen(p) { let L = Math.floor(Math.log2(p)) + 1; while (L > 1 && Math.pow(2, L - 1) > p) L--; while (Math.pow(2, L) <= p) L++; return L; }
function roundK(p, k) {
  if (p === 0) return { q: 0, d: 0 };
  const L = bitlen(p); let d = L - k;
  if (d <= 0) return { q: p, d: 0 };
  const step = Math.pow(2, d), h = step / 2;
  let q = Math.floor(p / step); const r = p - q * step;
  if (r > h || (r === h && (q % 2 === 1))) q++;
  if (q === Math.pow(2, k)) { q = q / 2; d++; }
  return { q, d };
}
function canon(q, d) { if (q === 0) return "0"; while (q % 2 === 0) { q /= 2; d++; } return q + ":" + d; }
function pathV5(acc, C) {
  if (acc === 0) return { value: "0", bf16: 0 };          // (float)0*ds = +0.0 → 0x0000
  const p = Math.abs(acc) * C;
  const r24 = roundK(p, 24), r8 = roundK(r24.q, 8);
  const expField = r24.d + E + 23 + 127;
  const bits = (acc < 0 ? 2147483648 : 0) + expField * 8388608 + (r24.q - 8388608);
  let upper = Math.floor(bits / 65536); const lower = bits % 65536;
  if (lower > 0x8000 || (lower === 0x8000 && (upper % 2 === 1))) upper++;
  return { value: canon(r8.q, r8.d + r24.d), bf16: upper % 65536 };
}
function pathV6(acc, C, e) {
  if (acc === 0) return { value: "0", bf16: 0 };
  const u = Math.abs(acc) * C; let d = bitlen(u) - 8;
  const step = Math.pow(2, d);
  let q = Math.floor(u / step); const r = u - q * step, h = step / 2;
  if (r > h || (r === h && (q % 2 === 1))) q++;
  if (q === 256) { q = 128; d++; }
  return { value: canon(q, d), bf16: ((acc < 0 ? 0x8000 : 0) + ((d + e + 134) << 7) + (q - 128)) & 0xffff };
}
function scan(C, hi, lo = 0, e = E) {
  let dv = 0, db = 0, first = null, n = 0;
  for (let acc = -hi; acc <= hi; acc++) {
    const m = Math.abs(acc); if (m > hi || m < lo) continue; n++;
    const a = pathV5(acc, C), b = pathV6(acc, C, e);
    const v = a.value !== b.value, bd = a.bf16 !== b.bf16;
    if (v) dv++; if (bd) db++;
    if ((v || bd) && !first) first = { acc, v5: a.bf16.toString(16).padStart(4, "0"), v6: b.bf16.toString(16).padStart(4, "0") };
  }
  return { C: "0x" + C.toString(16).toUpperCase(), hi, evaluated: n, diff_value: dv, diff_bits: db, first };
}
const out = {};
out.main_18bit = [scan(C_DOWN, 258064), scan(C_SHARED, 258064)];
out.corner_up_to_2p18 = [scan(C_DOWN, 262144), scan(C_SHARED, 262144)];
out.claimed_wrong_bound_256x127x127 = [scan(C_DOWN, 4129024), scan(C_SHARED, 4129024)];
// 分辨力对照：把真实常量逐 +1 扰动（非 dyadic 值），统计差异出现情况
const pert = [];
for (const base of [C_DOWN, C_SHARED]) {
  const row = [];
  for (let k = 1; k <= 24; k++) { const s = scan(base + k, 258064); if (s.diff_value > 0) row.push({ C: s.C, diff_value: s.diff_value, first: s.first }); }
  pert.push({ base: "0x" + base.toString(16).toUpperCase(), perturbations_with_diff: row.length, detail: row.slice(0, 3) });
}
out.control_constant_perturbation = pert;
const rnd = [];
for (const c of [0xFFFFFF, 0xAAAAAB, 0xD3A1B7, 0x800001, 0xB7A1C9, 0x9B9B9B]) { const s = scan(c, 258064); rnd.push({ C: s.C, diff_value: s.diff_value, first: s.first }); }
out.control_other_constants = rnd;
const __fs = await import("node:fs"); const __u = await import("node:url");
const __p = __u.fileURLToPath(import.meta.url).replace(/equiv_enum\.mjs$/, "equiv_enum.out.json");
__fs.writeFileSync(__p, JSON.stringify(out, null, 1) + "\n");
console.log(JSON.stringify(out, null, 1));
