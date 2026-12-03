#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""S4-C 出数：把 out/c_state.json + out/c_results.json 落成交付表（不含任何阈值判断）。"""
import os, json, statistics, time

W   = '/mnt/d/RouteB-work/T11-20261121-S4'
DL  = '/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付'
S4C = DL + '/7-审计与验收/T11-20261121/S4/C'

st = json.load(open(W + '/out/c_state.json', encoding='utf-8'))
rs = json.load(open(W + '/out/c_results.json', encoding='utf-8'))
builds, roms, runs = st['builds'], st['roms'], st['runs']
X0, T, TA = st['X0'], st['T'], st['T_alt']
SINGLE_DIGEST = '1b815094d7fce43caca4acec1a4a9b62217a3218fa16c18ac015b2e3c868e7d8'

def w(path, header, rows):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8', newline='\n') as f:
        f.write(','.join(header) + '\n')
        for r in rows:
            f.write(','.join('' if v is None else (('%.6f' % v) if isinstance(v, float) else str(v)) for v in r) + '\n')

# ---- builds.csv ----
symc = {'C-bare': None, 'C-T': st['sym_main'], 'A-T': st['sym_main'],
        'C-T2': st['sym_alt'], 'A-T2': st['sym_alt'],
        'C-single': st['sym_main'], 'A-single': st['sym_main']}
role = {'C-bare': 'selfcheck-bare-parent', 'C-T': 'measure-parent-T', 'A-T': 'measure-candidate-T',
        'C-T2': 'sensitivity-parent-T2', 'A-T2': 'sensitivity-candidate-T2'}
hdr = ['build_id', 'member', 'role', 'src', 'anchor', 'comp_words', 'rom_bytes', 'bios_sha256',
       'sim_rom_init_sha256', 'a2_frozen_sha_match', 'sym_common', 'sym_addr_diff', 'sym_size_diff',
       'single_session_digest', 'bit_exact', 'session', 'instructions', 'ibus_bytes', 'dbus_bytes', 'wall_s']
rows = []
for bid in ('C-bare', 'C-T', 'A-T', 'C-T2', 'A-T2'):
    b = builds[bid]
    s = symc[bid] or {}
    srun = runs.get('single/' + b['member']) if bid in ('C-T', 'A-T') else None
    rows.append([bid, b['member'], role[bid], b['src_rel'], b['anchor'] or '-', b['comp_words'],
                 b['rom_bytes'], b['bios_sha256'], b['init_sha256'],
                 st['sha_match'].get(bid, 'n/a'),
                 s.get('n_common', ''), s.get('addr_diff', ''), s.get('size_diff', ''),
                 srun['digest'] if srun else '', (srun['digest'] == SINGLE_DIGEST) if srun else '',
                 srun['cpu']['cycles'] if srun else '', srun['cpu']['instructions'] if srun else '',
                 srun['cpu']['ibus_bytes'] if srun else '', srun['cpu']['dbus_bytes'] if srun else '',
                 b['wall_s']])
w(S4C + '/builds.csv', hdr, rows)

# ---- runlog.csv ----
hdr = ['run', 'member', 'build_id', 'q', 'wall_s', 'pgrep_before', 'pgrep_after', 'digest', 'complete']
w(S4C + '/runlog.csv', hdr,
  [[r['run'], r['member'], r['build_id'], r['q'], r['wall_s'], r['pgrep_before'], r['pgrep_after'],
    r['digest'], (r['complete'] or 'NO_COMPLETE')] for r in st['runlog']])

# ---- per-question.csv ----
hdr = ['q', 'prompt_tokens', 'p3', 'parent_session', 'cand_session', 'delta_pp', 'known_offset_pp',
       'known_offset_strict_pp', 'adjusted_pp', 'cumulative_pp', 'ttft_parent', 'ttft_cand',
       'decode_parent', 'decode_cand', 'regress_pct', 'verdict',
       'count_parent', 'count_cand', 'tokens', 'f1', 'delta_instr', 'delta_ibus', 'delta_dbus']
rows = []
for r in rs.get('per_question', []):
    rows.append([r['q'], r['prompt_tokens'], r['p3'], r['parent_session'], r['cand_session'],
                 r['delta_measured_pp'], r['known_offset_main_pp'], r['known_offset_strict_pp'],
                 r['delta_adjusted_pp'], r['cumulative_pp'], r['ttft_parent'], r['ttft_cand'],
                 r['decode_parent'], r['decode_cand'], r['regress_pct'], r['verdict'],
                 r['count_parent'], r['count_cand'], r['tokens'], r['f1'],
                 r['delta_instr'], r['delta_ibus'], r['delta_dbus']])
w(S4C + '/per-question.csv', hdr, rows)

# ---- sensitivity.csv ----
hdr = ['q', 'p3', 'parent_session_T46228', 'cand_session_T46228', 'parent_session_T46436',
       'cand_session_T46436', 'delta_T46228', 'delta_T46436', 'offset_pp']
w(S4C + '/sensitivity.csv', hdr,
  [[s['q'], s['p3'], s['parent_session_T46228'], s['cand_session_T46228'],
    s['parent_session_T46436'], s['cand_session_T46436'], s['delta_T46228'], s['delta_T46436'],
    s['offset_pp']] for s in rs['sensitivity']])

# ---- voided.csv ----
w(S4C + '/voided.csv', ['q', 'reason', 'parent_eq_archive', 'cand_eq_archive', 'parent_tokens', 'cand_tokens', 'arch_tokens'],
  [[v['q'], v['reason'], v['parent_eq_archive'], v['cand_eq_archive'], v['parent_tokens'],
    v['cand_tokens'], v['arch_tokens']] for v in rs['voided']])

# ---- results.json（交付版，S4/B test/report-r2 §4.2 的权威句写进 uncertainty 字段）----
out = {
 'schema_version': 1, 'task_id': 'S4-C', 'generated': rs['generated'],
 'X0': X0, 'T': T, 'T_alt': TA, 'anchor': 'norm', 'K_words': 24,
 'members': rs['members'],
 'n_questions': rs['n_questions'], 'n_voided': rs['n_voided'],
 'mean_cumulative_pp': rs['mean_cumulative_pp'], 'median_cumulative_pp': rs['median_cumulative_pp'],
 'spread_cumulative_pp': rs['spread_cumulative_pp'],
 'mean_median_disagree_pp': rs['mean_median_disagree_pp'],
 'verdict_value_pp': rs['verdict_value_pp'], 'verdict_basis': rs['verdict_basis'],
 'mean_delta_measured_pp': rs['mean_delta_measured_pp'],
 'mean_known_offset_main_pp': rs['mean_known_offset_main_pp'],
 'mean_known_offset_strict_pp': rs['mean_known_offset_strict_pp'],
 'mean_delta_adjusted_pp': rs['mean_delta_adjusted_pp'],
 'median_delta_adjusted_pp': rs['median_delta_adjusted_pp'],
 'max_regress_pct': rs['max_regress_pct'],
 'signature_constant_pp': rs['signature_constant_pp'],
 'known_offset': {'main_col': '100*3*(232/4)*p3(q)/X0', 'strict_col': '100*3*(136/4)*p3(q)/X0',
                  'note': 'p3(q) 取该题 STUDENT_NATIVE_CPU_COMPLETE 行；主栏判档'},
 'sensitivity': rs['sensitivity'],
 'sensitivity_note': '两题（q03/q08）在 T=46,228 与 T′=46,436 的 (C,V) 差分对照；只给量级，不外推成每题确定值',
 'verdict': rs['verdict'],
 'verdict_rule': '主判据 = 12 题 cumulative 均值；中位数并列；分歧 >=0.2 pp 取低；>=10.0 记 TIER2_CANDIDATE，否则 NOT_CROSSED',
 'f1_all_ok': rs['f1_all_ok'],
 'uncertainty': {
   'authority_quote': '等大配对的增量对两成员的绝对填充量（即热代码的落位）敏感：在差分恒为 136 B、锚点 K 恒为 96 B 的条件下，把绝对填充从 (136, 0) 提到 (344, 208)，Δ(C,V) 就从 4.6581 pp 变到 4.0779 pp，偏移 −0.5802 pp（≈88 σ_th，且跑次噪声为 0 cycles）。',
   'quote_source': '7-审计与验收/T11-20261121/S4/B/test/report-r2.md §4.2',
   'sigma_th': 0.0066, 'sigma_th_scope': '只覆盖重复性（本机实测跑次噪声 0 cycles）',
   'method_uncertainty_pp_at_least': 0.5802,
   'conversion_cap_pp': 0.718,
   'note': '9.1187 pp 是 T=46,228 单点测量；距 10% 档线 0.8813 pp 在本方法精度内不可判定'},
 'voided': rs['voided']}
with open(S4C + '/results.json', 'w', encoding='utf-8', newline='\n') as f:
    json.dump(out, f, ensure_ascii=False, indent=1)
print('wrote builds.csv runlog.csv per-question.csv sensitivity.csv voided.csv results.json')
print(json.dumps(out, ensure_ascii=False, indent=1))
