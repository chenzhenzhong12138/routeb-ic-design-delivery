
# -*- coding: utf-8 -*-
"""S4-C 收尾：读 out/c_state.json（30 次运行已全部落盘）出 results.json + report12.py 的表。"""
import os, json, statistics, time, hashlib

W   = '/mnt/d/RouteB-work/T11-20261121-S4'
DL  = '/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付'
S4C = DL + '/7-审计与验收/T11-20261121/S4/C'
ARCH = DL + '/8-本轮实验/CPU-Nano固定ROM-组合冻结12题-1794286018612642703'
X0, T, TA, S2_CUM = 7184546, 46228, 46436, 4.5235
comp_main = {'C': T - 45996, 'A': T - 46132}

st = json.load(open(W + '/out/c_state.json', encoding='utf-8'))
runs, pt = st['runs'], {int(k): v for k, v in st['pt'].items()}

def parse(raw):
    ex = {'steps': [], 'ops': {}, 'cpu': None, 'complete': None, 'complete_line': None}
    for ln in raw.splitlines():
        if ln.startswith('STUDENT_NATIVE_TOKEN '):
            d = dict(x.split('=', 1) for x in ln.split()[1:])
            ex['steps'].append({'step': int(d['step']), 'token': int(d['token']),
                                'elapsed': int(d['elapsed_cycles'].split(':')[-1])})
        elif ln.startswith('STUDENT_NATIVE_OPERATOR '):
            d = dict(x.split('=', 1) for x in ln.split()[1:])
            ex['ops'][d['op']] = int(d['cycles'].split(':')[-1])
        elif ln.startswith('STUDENT_NATIVE_CPU_COMPLETE '):
            ex['complete_line'] = ln.strip()
            ex['complete'] = dict(x.split('=', 1) for x in ln.split()[1:])
        elif ln.startswith('STUDENT_NATIVE_CPU '):
            d = dict(x.split('=', 1) for x in ln.split()[1:])
            ex['cpu'] = {k: int(v.split(':')[-1]) for k, v in d.items()}
    ex['steps'].sort(key=lambda s: s['step'])
    ex['tokens'] = [[s['step'], s['token']] for s in ex['steps']]
    return ex

arch = {}
for q in range(12):
    raw = open('%s/%02d/console.log' % (ARCH, q), encoding='utf-8', errors='replace').read().replace('\r', '')
    arch[q] = parse(raw)

def metrics(ex):
    s = ex['steps']
    ttft = s[0]['elapsed'] if s else None
    if len(s) >= 2:
        d = [s[i]['elapsed'] - s[i-1]['elapsed'] for i in range(1, len(s))]
        return ttft, sum(d) / float(len(d)), min(d), max(d)
    return ttft, None, None, None

rows, voided = [], []
for q in range(12):
    a, ec, ea = arch[q], runs['q%02d/C' % q], runs['q%02d/A' % q]
    f1_c = ec['tokens'] == a['tokens']
    f1_a = ea['tokens'] == a['tokens']
    p3 = int(ec['complete']['p3']); p3a = int(ea['complete']['p3'])
    ko = 100.0 * 3 * (comp_main['C'] / 4.0) * p3 / X0
    kos = 100.0 * 3 * ((comp_main['C'] - comp_main['A']) / 4.0) * p3 / X0
    sc, sa = ec['cpu']['cycles'], ea['cpu']['cycles']
    dm = 100.0 * (sc - sa) / X0
    da = dm - ko
    regress = 100.0 * (sa - sc) / sc
    ttc, decc, dminc, dmaxc = metrics(ec)
    tta, deca, dmina, dmaxa = metrics(ea)
    f1 = f1_c and f1_a
    row = {'q': 'q%02d' % q, 'prompt_tokens': pt[q], 'p3': p3, 'p3_cand': p3a,
           'count_parent': ec['complete']['count'], 'count_cand': ea['complete']['count'],
           'arch_count': a['complete']['count'],
           'tokens': ' '.join(str(t) for _, t in ec['tokens']),
           'f1_parent_eq_archive': f1_c, 'f1_cand_eq_archive': f1_a, 'f1': f1,
           'parent_session': sc, 'cand_session': sa,
           'delta_measured_pp': dm, 'known_offset_main_pp': ko, 'known_offset_strict_pp': kos,
           'delta_adjusted_pp': da, 'cumulative_pp': S2_CUM + da,
           'ttft_parent': ttc, 'ttft_cand': tta, 'decode_parent': decc, 'decode_cand': deca,
           'decode_min_parent': dminc, 'decode_max_parent': dmaxc,
           'decode_min_cand': dmina, 'decode_max_cand': dmaxa,
           'regress_pct': regress,
           'parent_instr': ec['cpu']['instructions'], 'cand_instr': ea['cpu']['instructions'],
           'delta_instr': ea['cpu']['instructions'] - ec['cpu']['instructions'],
           'parent_ibus': ec['cpu']['ibus_bytes'], 'cand_ibus': ea['cpu']['ibus_bytes'],
           'delta_ibus': ea['cpu']['ibus_bytes'] - ec['cpu']['ibus_bytes'],
           'parent_dbus': ec['cpu']['dbus_bytes'], 'cand_dbus': ea['cpu']['dbus_bytes'],
           'delta_dbus': ea['cpu']['dbus_bytes'] - ec['cpu']['dbus_bytes'],
           'parent_dma': ec['cpu']['dma_bytes'], 'cand_dma': ea['cpu']['dma_bytes'],
           'parent_ops': ec['ops'], 'cand_ops': ea['ops'],
           'parent_complete_line': ec['complete_line'], 'cand_complete_line': ea['complete_line'],
           'arch_complete_line': a['complete_line'],
           'wall_parent_s': ec['wall_s'], 'wall_cand_s': ea['wall_s'],
           'parent_digest': ec['digest'], 'cand_digest': ea['digest']}
    if not f1:
        row['verdict'] = 'VOID(F1)'
        voided.append({'q': 'q%02d' % q, 'reason': 'F1 token mismatch', 'parent_eq_archive': f1_c,
                       'cand_eq_archive': f1_a,
                       'parent_tokens': ' '.join(str(t) for _, t in ec['tokens']),
                       'cand_tokens': ' '.join(str(t) for _, t in ea['tokens']),
                       'arch_tokens': ' '.join(str(t) for _, t in a['tokens'])})
    elif regress > 5.0:
        row['verdict'] = 'FAIL(F4)'
    else:
        row['verdict'] = 'PASS'
    rows.append(row)

good = [r for r in rows if r['verdict'] == 'PASS']
cums = [r['cumulative_pp'] for r in good]
deltas = [r['delta_adjusted_pp'] for r in good]
mean_cum = statistics.fmean(cums); med_cum = statistics.median(cums)
spread = max(cums) - min(cums); disagree = abs(mean_cum - med_cum)
if disagree >= 0.2:
    value, basis = min(mean_cum, med_cum), 'lower_of_mean_median(disagree>=0.2)'
else:
    value, basis = mean_cum, 'mean(disagree<0.2)'

sens = []
for q in (3, 8):
    r0 = next(r for r in rows if r['q'] == 'q%02d' % q)
    ec2, ea2 = runs['q%02d/C/T2' % q], runs['q%02d/A/T2' % q]
    d2 = 100.0 * (ec2['cpu']['cycles'] - ea2['cpu']['cycles']) / X0
    sens.append({'q': 'q%02d' % q, 'p3': int(ec2['complete']['p3']),
                 'parent_session_T46228': r0['parent_session'], 'cand_session_T46228': r0['cand_session'],
                 'parent_session_T46436': ec2['cpu']['cycles'], 'cand_session_T46436': ea2['cpu']['cycles'],
                 'delta_T46228': r0['delta_measured_pp'], 'delta_T46436': d2,
                 'offset_pp': d2 - r0['delta_measured_pp'],
                 'tokens_eq_archive_C': ec2['tokens'] == arch[q]['tokens'],
                 'tokens_eq_archive_A': ea2['tokens'] == arch[q]['tokens']})

res = {'schema_version': 1, 'task_id': 'S4-C',
       'generated': time.strftime('%Y-%m-%dT%H:%M:%S%z'),
       'X0': X0, 'T': T, 'T_alt': TA, 'anchor': 'norm', 'K_words': 24,
       'members': {'C': {'src': 'src/combo_nano.c', 'bare_bytes': 45996, 'comp_bytes': comp_main['C']},
                   'A': {'src': 'src/V5_nano.c', 'bare_bytes': 46132, 'comp_bytes': comp_main['A']}},
       'n_questions': len(rows), 'n_voided': len(voided),
       'mean_cumulative_pp': mean_cum, 'median_cumulative_pp': med_cum,
       'spread_cumulative_pp': spread, 'mean_median_disagree_pp': disagree,
       'verdict_value_pp': value, 'verdict_basis': basis,
       'mean_delta_measured_pp': statistics.fmean([r['delta_measured_pp'] for r in good]),
       'mean_known_offset_main_pp': statistics.fmean([r['known_offset_main_pp'] for r in good]),
       'mean_known_offset_strict_pp': statistics.fmean([r['known_offset_strict_pp'] for r in good]),
       'mean_delta_adjusted_pp': statistics.fmean(deltas),
       'median_delta_adjusted_pp': statistics.median(deltas),
       'max_regress_pct': max(r['regress_pct'] for r in rows),
       'signature_constant_pp': S2_CUM,
       'sensitivity': sens,
       'verdict': ('TIER2_CANDIDATE' if value >= 10.0 else 'NOT_CROSSED'),
       'f1_all_ok': all(r['f1'] for r in rows),
       'per_question': rows, 'voided': voided}
json.dump(res, open(W + '/out/c_results.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

print('MEAN_CUM %.4f  MEDIAN %.4f  SPREAD %.4f  DISAGREE %.4f' % (mean_cum, med_cum, spread, disagree))
print('VALUE %.4f basis=%s verdict=%s f1_all=%s voided=%d' % (value, basis, res['verdict'], res['f1_all_ok'], len(voided)))
print('mean_delta_measured %.4f  mean_ko_main %.4f  mean_ko_strict %.4f  max_regress %.4f' % (
      res['mean_delta_measured_pp'], res['mean_known_offset_main_pp'], res['mean_known_offset_strict_pp'], res['max_regress_pct']))
for r in rows:
    print('%s pt=%2d p3=%2d par=%9d cand=%9d dpp=%+.4f ko=%+.4f adj=%+.4f cum=%+.4f reg=%+.3f%% dinstr=%+8d dibus=%+8d ddbus=%+7d %s' % (
        r['q'], r['prompt_tokens'], r['p3'], r['parent_session'], r['cand_session'],
        r['delta_measured_pp'], r['known_offset_main_pp'], r['delta_adjusted_pp'], r['cumulative_pp'],
        r['regress_pct'], r['delta_instr'], r['delta_ibus'], r['delta_dbus'], r['verdict']))
for s in sens:
    print('SENS %s p3=%d d_T=%.4f d_T2=%.4f offset=%+.4f tok_ok=%s/%s' % (
        s['q'], s['p3'], s['delta_T46228'], s['delta_T46436'], s['offset_pp'],
        s['tokens_eq_archive_C'], s['tokens_eq_archive_A']))
print('DONE_FINISH')
