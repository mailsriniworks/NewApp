"""Back-solve the profit condition: what has to be true for 24-month profit?
Two families: (a) demand scale on top of the optimized operating stack,
(b) the minimum sustainable volume implied by unit economics."""
import json
import numpy as np
import sim

SEED = 20270110
R = 2000
P = sim.draw(np.random.default_rng(SEED), R)

# the optimized operating stack from leverage.py (best non-demand choices)
STACK = dict(ad_mult=0.35, fee=12, s=0.25,
             stress={'fx_mult': 0.72, 'org_mult': 2.0, 'g_mult': 1.5,
                     'over': {'loss': 0.04}, 'name': 'stack'})

def go(dem=None, extra_stress=None, **kw):
    st = dict(STACK['stress'])
    if extra_stress:
        st.update(extra_stress)
    a = dict(ad_mult=STACK['ad_mult'], fee=STACK['fee'], s=STACK['s'])
    a.update(kw)
    o = sim.run(seed=SEED, R=R, params=P, stress=st, **a)
    if dem is not None:
        st2 = dict(st); st2['demand_mult'] = dem
        o = sim.run(seed=SEED, R=R, params=P, stress=st2, **a)
    return o

print('== profit search: demand scale on the optimized stack ==', flush=True)
rows = []
for dm in (1.0, 1.25, 1.5, 1.75, 2.0, 2.5, 3.0):
    o = go(dem=dm)
    m = float(np.median(o['result']))
    rows.append({'demand_mult': dm, 'median': m, 'p_lose': o['p_lose'],
                 'orders_day': float(o['deliv'].mean() / 731),
                 'pph': float(np.median(o['pph'])),
                 'peak_cash': float(np.median(o['peak_cash']))})
    print('  dem x%.2f  med %+9.0f  p_lose %.2f  ord/d %.2f  $/hr %6.2f  peak$ %6.0f' % (
        dm, m, o['p_lose'], rows[-1]['orders_day'], rows[-1]['pph'], rows[-1]['peak_cash']),
        flush=True)

# interpolate the demand multiplier where the median crosses zero
xs = [r['demand_mult'] for r in rows]
ys = [r['median'] for r in rows]
d_star = None
for i in range(len(rows) - 1):
    if ys[i] < 0 <= ys[i + 1]:
        f = -ys[i] / (ys[i + 1] - ys[i])
        d_star = xs[i] + f * (xs[i + 1] - xs[i])
        break
print('\nmedian-profit crossing at demand multiplier ~%.2f' % (d_star or float('nan')))

# what repeat+referral alone would need (no extra ad money)
print('\n== alternative: hold ads flat, lift repeat rate ==', flush=True)
rr = []
for mult in (1.0, 2.0, 3.0, 4.0):
    o = go(extra_stress={'repu_mult': mult})
    m = float(np.median(o['result']))
    rr.append({'repu_mult': mult, 'median': m, 'p_lose': o['p_lose'],
               'orders_day': float(o['deliv'].mean() / 731)})
    print('  repeat x%.1f  med %+9.0f  ord/d %.2f' % (mult, m, rr[-1]['orders_day']), flush=True)

# AOV ladder: what average order value makes the stack pay for itself
print('\n== AOV ladder on the optimized stack ==', flush=True)
ao = []
for v in (62, 75, 85, 95, 110, 125):
    o = go(extra_stress={'over': {'loss': 0.04, 'aov': float(v)}})
    m = float(np.median(o['result']))
    ao.append({'aov': v, 'median': m, 'p_lose': o['p_lose'],
               'orders_day': float(o['deliv'].mean() / 731)})
    print('  AOV $%3d  med %+9.0f  p_lose %.2f  ord/d %.2f' % (
        v, m, o['p_lose'], ao[-1]['orders_day']), flush=True)
aov_star = None
for i in range(len(ao) - 1):
    if ao[i]['median'] < 0 <= ao[i + 1]['median']:
        f = -ao[i]['median'] / (ao[i + 1]['median'] - ao[i]['median'])
        aov_star = ao[i]['aov'] + f * (ao[i + 1]['aov'] - ao[i]['aov'])
        break

# pure unit-economics floor: contribution after fixed at baseline volume
o = go()
ue = {}
dv = np.maximum(o['deliv'], 1)
for k, src in (('rev', 'rev'), ('flowers', 'flowers_net'), ('pack', 'pack'),
               ('card', 'card'), ('deliv', 'cou'), ('refunds', 'refd'),
               ('helpers', 'hel'), ('ads', 'ads'), ('fixed', 'fx')):
    ue[k] = float(np.median(o[src] / dv))
contrib = ue['rev'] - sum(ue[k] for k in ('flowers', 'pack', 'card', 'deliv', 'refunds',
                                          'helpers', 'ads'))
ue['contribution_per_order'] = contrib
ue['fixed_per_order'] = ue['fixed']
ue['breakeven_orders_per_year'] = float(np.median(o['fx'] / np.maximum(contrib, 1e-9)) / 2) if contrib > 0 else None
print('\nunit econ on stack: revenue %.2f  variable %.2f  contribution %.2f  fixed/order %.2f'
      % (ue['rev'], ue['rev'] - contrib, contrib, ue['fixed']))
if ue['contribution_per_order'] > 0:
    print('break-even volume = %.0f delivered orders over 24 months (%.1f/day)' % (
        ue['breakeven_orders_per_year'] * 2, ue['breakeven_orders_per_year'] * 2 / 731))

json.dump({'stack_demand_ladder': rows, 'd_star': d_star, 'repeat_ladder': rr,
           'aov_ladder': ao, 'aov_star': aov_star, 'stack_unit_econ': ue},
          open('out/profit.json', 'w'), indent=1)
print('\nwrote out/profit.json')
