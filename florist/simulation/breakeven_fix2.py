"""Correct the two derived figures on the page:
1) stack break-even volume = median((fixed+startup)/contribution) per run
2) orders/day at the profit crossing = interpolated on the STACK ladder."""
import json
import numpy as np
import sim

PR = json.load(open('out/profit.json'))
R = json.load(open('out/results.json'))
P = sim.draw(np.random.default_rng(R['seed']), 2000)

# reproduce the optimized stack exactly as leverage.py/profit.py built it
o = sim.run(seed=R['seed'], R=2000, params=P, ad_mult=0.35, fee=12, s=0.25,
            stress={'fx_mult': 0.72, 'org_mult': 2.0, 'g_mult': 1.5,
                    'over': {'loss': 0.04}, 'name': 'stack'})
dv = np.maximum(o['deliv'], 1)
contrib = (o['rev'] - o['flowers_net'] - o['pack'] - o['card'] - o['cou']
           - o['refd'] - o['cb'] - o['hel'] - o['ads']) / dv
fixed_tot = o['fx'] + o['start'] + o['em_d'] * 0   # startup + fixed, dollars over 24 mo
ok = contrib > 0
be_total = float(np.median(fixed_tot[ok] / contrib[ok]))
print('stack: median contribution/order %.2f | fixed+startup/run %.0f | break-even volume %.0f orders over 24mo (%.2f/day)'
      % (np.median(contrib), np.median(fixed_tot), be_total, be_total / 731))

# interpolated orders/day at the median-profit crossing of the stack demand ladder
rows = PR['stack_demand_ladder']
xs = [r['demand_mult'] for r in rows]
ys = [r['median'] for r in rows]
od = [r['orders_day'] for r in rows]
dstar = None
ord_at = None
for i in range(len(rows) - 1):
    if ys[i] < 0 <= ys[i + 1]:
        f = -ys[i] / (ys[i + 1] - ys[i])
        dstar = xs[i] + f * (xs[i + 1] - xs[i])
        ord_at = od[i] + f * (od[i + 1] - od[i])
        break
print('crossing at demand x%.2f -> %.2f delivered orders/day (stack basis)' % (dstar, ord_at))

PR['stack_be_orders_total'] = be_total
PR['stack_be_orders_month'] = be_total / 24
PR['d_star'] = dstar
PR['d_star_orday'] = ord_at
json.dump(PR, open('out/profit.json', 'w'), indent=1)
print('patched out/profit.json')
