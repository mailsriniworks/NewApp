"""Leverage sweep + profit-path test. Adds to out/results.json.
Baseline engine unchanged; these use new optional knobs only."""
import json, time
import numpy as np
import sim

t0 = time.time()
SEED = 20270110
R = 2000
P = sim.draw(np.random.default_rng(SEED), R)

def med(**kw):
    stress = dict(kw.pop('stress', {}))
    o = sim.run(seed=SEED, R=R, params=P, stress=stress, **kw)
    return float(np.median(o['result'])), o

base_m, base_o = med()
print('reproduced baseline median %.0f (was -27690 expected)' % base_m, flush=True)

# ---- ONE-AT-A-TIME leverage: swing each assumption to its low/high prior ----
# For lognormals use median*(1 sigma up/down); for triangles use lo/hi.
LEVERS = [
    ('Paid cost per customer $40 (L, sigma .54)', 'cpc',        (40 / 1.72, 40 * 1.72)),
    ('Market responsiveness 1.0 (L, sigma .35)', 'market',     (1 / 1.42, 1 * 1.42)),
    ('Valentine organic peak x8 (L, sigma .45)',  'ov1',        (8 / 1.57, 8 * 1.57)),
    ("Mother's organic peak x4 (L, sigma .40)",   'om1',        (4 / 1.49, 4 * 1.49)),
    ('Organic orders/day at launch 0.30',         'org0',       (0.30 / 1.82, 0.30 * 1.82)),
    ('Organic monthly growth 0.08',               'g',          (0.08 / 2.01, 0.08 * 2.01)),
    ('Repeat rate per customer/yr 0.30',          'repu',       (0.30 / 1.65, 0.30 * 1.65)),
    ('Average order value $62',                   'aov',        (62 / 1.13, 62 * 1.13)),
    ('Flower cost share 0.31 (T .26-.38)',        'fshare',     (0.26, 0.38)),
    ('Shelf life 6d (T 4.5-8)',                   'shelf',      (4.5, 8.0)),
    ('Cooler capacity 50 BE (T 30-90)',           'cooler',     (30.0, 90.0)),
    ('Processing loss 7% (T 3-12)',               'loss',       (0.03, 0.12)),
    ('Packaging $4 (T 2.5-6)',                    'pack',       (2.5, 6.0)),
    ('Fixed costs/mo ~$580 (T)',                  'fx',         (400.0, 1070.0)),
    ('Courier failure 3.5% (T 2-7)',              'fail',       (0.02, 0.07)),
    ('Far-delivery share 0.40 (T .25-.60)',       'far',        (0.25, 0.60)),
    ('Valentine paid conversion uplift 2.5x',     'up_v',       (2.5 / 1.35, 2.5 * 1.35)),
    ('Wholesale Valentine markup 1.5x (T 1.2-2)', 'ws_v',       (1.2, 2.0)),
]
rows = []
for label, key, (lo, hi) in LEVERS:
    m_lo, _ = med(stress={'name': 'lo', 'over': {key: lo}})
    m_hi, _ = med(stress={'name': 'hi', 'over': {key: hi}})
    swing = abs(m_hi - m_lo)
    rows.append({'label': label, 'low_val': lo, 'high_val': hi,
                 'at_low': m_lo, 'at_high': m_hi, 'swing': swing,
                 'best_dir': 'high' if m_hi > m_lo else 'low'})
    print('  %-45s lo %+9.0f  hi %+9.0f  swing %8.0f' % (label, m_lo, m_hi, swing), flush=True)

# ---- demand scale lever (not a prior, but the single biggest unknown) ----
for dm in (0.5, 0.75, 1.0, 1.5, 2.0, 3.0):
    m, _ = med(stress={'name': 'dem', 'demand_mult': dm})
    rows.append({'label': 'Total demand multiplier (all channels)', 'low_val': 0.5,
                 'high_val': 3.0, 'at_low': m, 'at_high': m, 'swing': abs(m - base_m),
                 'best_dir': 'x%.2f' % dm, 'is_scale': True, 'scale': dm})

rows.sort(key=lambda r: -r['swing'])
json.dump(rows, open('out/leverage.json', 'w'), indent=1)

# ---- PROFIT PATH: stacked best-case operating choices ----
print('\n== profit path build-up ==', flush=True)
steps = [
    ('Baseline as briefed', {}),
    ('+ ads holiday-only (x0.35 spend)', {'ad_cut': 0.35}),
    ('+ delivery fee $12', {'fee': 12}),
    ('+ buy tighter s=0.25', {'s': 0.25}),
    ('+ leaner fixed $420/mo', {'fx_mult': 0.72}),
    ('+ better SEO engine (org x2, g x1.5)', {'org_mult': 2.0, 'g_mult': 1.5}),
    ('+ disciplined shelf/waste (loss 4%)', {'over': {'loss': 0.04}}),
    ('+ Valentine pre-sell deposits (cap 70 all 8 days)', {'presell': True}),
]
path = []
cum = {}
for name, ch in steps:
    cum = {**cum, **ch}
    kw = {}
    stress = {}
    for k, v in cum.items():
        if k == 'ad_cut':
            kw['ad_mult'] = v
        elif k == 'fee':
            kw['fee'] = v
        elif k == 's':
            kw['s'] = v
        else:
            stress[k] = v
    if cum.get('presell'):
        stress.setdefault('cap_override', [])
        stress['cap_override'] = stress['cap_override'] + [
            [sim.ix(__import__('datetime').date(2027, 2, 6)), sim.ix(__import__('datetime').date(2027, 2, 14)), 70],
            [sim.ix(__import__('datetime').date(2028, 2, 5)), sim.ix(__import__('datetime').date(2028, 2, 13)), 70]]
        stress.pop('presell', None)
    m, o = med(stress=stress, **kw)
    path.append({'step': name, 'median': m, 'p_lose': o['p_lose'],
                 'orders_day': float(o['deliv'].mean() / 731),
                 'pph': float(np.median(o['pph'])),
                 'waste_pct': 100 * float(np.median(o['waste_pct']))})
    print('  %-45s med %+9.0f  p_lose %.2f  ord/d %.1f  $/hr %.1f' % (
        name, m, o['p_lose'], path[-1]['orders_day'], path[-1]['pph']), flush=True)

# best single-cell + best combined stress-survival check
best = path[-1]
surv = []
for cfg in json.load(open('out/results.json'))['stress']:
    pass
d = json.load(open('out/results.json'))
d['leverage_top'] = rows[:12]
d['profit_path'] = path
d['leverage_runtime_s'] = time.time() - t0
json.dump(d, open('out/results.json', 'w'), indent=1)
print('\nDONE %.0fs' % (time.time() - t0))
