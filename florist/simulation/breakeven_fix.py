"""Fix the break-even grid: brief asks for PAID CUSTOMER COST multiplier
(cpc_mult, which raises cost per acquisition), not a paid-demand multiplier."""
import json
import numpy as np
import sim

SEED = 20270110
R = 2000
P = sim.draw(np.random.default_rng(SEED), R)

be = []
for dm in (1.0, 1.5, 2.0, 3.0, 4.0):
    row = []
    for cm in (0.5, 1.0, 2.0):
        o = sim.run(seed=SEED, R=R, params=P,
                    stress={'name': 'be', 'demand_mult': dm, 'cpc_mult': cm})
        g = {'demand_mult': dm, 'cpc_mult': cm,
             'median': float(np.median(o['result'])),
             'orders_day': float(o['deliv'].mean() / 731.0),
             'p_lose': o['p_lose'],
             'cac': float(np.median(o['cac']))}
        be.append(g)
        row.append(g)
    print('dem x%.1f: ' % dm + '  '.join(
        'cpc x%.1f -> %+9.0f (%.2f/d, cac $%.0f)' % (r['cpc_mult'], r['median'],
                                                     r['orders_day'], r['cac']) for r in row),
        flush=True)

d = json.load(open('out/results.json'))
d['breakeven'] = be
json.dump(d, open('out/results.json', 'w'), indent=1)
print('\npatched out/results.json breakeven')
