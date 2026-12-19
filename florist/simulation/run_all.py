import json, time, os
import numpy as np
import sim

os.makedirs('out', exist_ok=True)
SEED = 20270110
t_start = time.time()

def summarize(o, extra=None):
    """Percentiles + the metric block the brief asks for."""
    r = o['result']
    d = {
        'name': o['name'], 'R': o['R'], 's': o['s'], 'fee': o['fee'],
        'delivery': o['delivery'], 'ad_mult': o['ad_mult'],
        'pct': {k: float(np.percentile(r, k)) for k in (5, 10, 50, 90, 95)},
        'mean_result': float(np.mean(r)),
        'p_lose': o['p_lose'], 'p_broke': o['p_broke'], 'p_below10k': o['p_below10k'],
        'peak_cash_p50': float(np.median(o['peak_cash'])),
        'peak_cash_p95': float(np.percentile(o['peak_cash'], 95)),
        'cash_m6_p50': float(np.median(o['cash_m6'])),
        'cash_m12_p50': float(np.median(o['cash_m12'])),
        'y2_op_p50': float(np.median(o['y2_op'])),
        'val27_orders_p50': float(np.median(o['val27_orders'])) if o['val27_orders'] is not None else None,
        'val27_cash_p50': float(np.median(o['val27_cash'])) if o['val27_cash'] is not None else None,
        'waste_pct_p50': 100 * float(np.median(o['waste_pct'])),
        'flower_pct_p50': 100 * float(np.median(o['flower_pct'])),
        'delivery_per_order_p50': float(np.median(o['deliv_per'])),
        'cac_p50': float(np.median(o['cac'])),
        'profit_per_hour_p50': float(np.median(o['pph'])),
        'orders_delivered_per_day': float(np.mean(o['deliv']) / 731.0),
        'revenue_p50': float(np.median(o['rev'])),
        'profit_p50': float(np.median(o['profit'])),
        'turn_away_pct': 100 * float(np.mean(o['turn'] / np.maximum(o['arr'], 1))),
        'lost_stock_pct': 100 * float(np.mean(o['lost'] / np.maximum(o['arr'], 1))),
        'refund_pct': 100 * float(np.mean(o['refunds'] / np.maximum(o['arr'], 1))),
        'deliv_per_order_p50': float(np.median(o['deliv'])),
        'arr_p50': float(np.median(o['arr'])),
        'checks': {'stems': o['chk_stems'], 'orders': o['chk_orders'], 'cash': o['chk_cash']},
    }
    if extra:
        d.update(extra)
    return d


# ---------- 1. baseline 10,000 runs ----------
print('== baseline 10k ==', flush=True)
P10k = sim.draw(np.random.default_rng(SEED), 10000)
base = sim.run(seed=SEED, R=10000, s=0.5, fee=8.0, delivery='courier',
               params=P10k, keep_daily=True)
baseline = summarize(base)
json.dump({'baseline': baseline}, open('out/results.json', 'w'))
print('median %.0f p5 %.0f p95 %.0f p_lose %.3f p_broke %.3f' % (
    baseline['pct'][50], baseline['pct'][5], baseline['pct'][95],
    baseline['p_lose'], baseline['p_broke']), flush=True)
print('checks', baseline['checks'], 'elapsed %.0fs' % (time.time() - t_start), flush=True)

# ---------- unit economics per delivered order (baseline medians) ----------
def unit_econ(o):
    dv = np.maximum(o['deliv'], 1)
    def per(x):  # $ per delivered order, run-level then median
        return float(np.median(x / dv))
    ue = {
        'revenue': per(o['rev']),
        'flowers_net_of_salvage': per(o['flowers_net']),
        'packaging': per(o['pack']),
        'card_fee': per(o['card']),
        'delivery': per(o['cou']),
        'refunds': per(o['refd'] + o['cb']),
        'helpers': per(o['hel']),
        'ads': per(o['ads']),
        'fixed': per(o['fx'] + o['start']),
    }
    ue['contribution_before_fixed'] = (ue['revenue'] - ue['flowers_net_of_salvage']
        - ue['packaging'] - ue['card_fee'] - ue['delivery'] - ue['refunds']
        - ue['helpers'] - ue['ads'])
    ue['profit_per_order'] = ue['contribution_before_fixed'] - ue['fixed']
    return ue

baseline['unit_economics'] = unit_econ(base)

# ---------- 3. policy grid 3,000 runs, shared params ----------
print('== policy grid 3k ==', flush=True)
P3k = sim.draw(np.random.default_rng(SEED), 3000)
grid = []
for s in (0.0, 0.5, 1.0):
    for fee in (0, 8, 12):
        for delivery in ('courier', 'driver'):
            o = sim.run(seed=SEED, R=3000, s=s, fee=fee, delivery=delivery, params=P3k)
            g = summarize(o)
            grid.append({'s': s, 'fee': fee, 'delivery': delivery,
                         'median': g['pct'][50], 'p_lose': g['p_lose'],
                         'p_broke': g['p_broke'], 'peak_cash_p50': g['peak_cash_p50'],
                         'orders_day': g['orders_delivered_per_day'],
                         'pph': g['profit_per_hour_p50']})
            print('  s=%.1f fee=%d %-7s med %.0f plose %.2f' % (
                s, fee, delivery, g['pct'][50], g['p_lose']), flush=True)

# ad-spend ladder
print('== ad ladder ==', flush=True)
adl = []
for am in (0.0, 0.5, 1.0, 2.0, 3.0):
    o = sim.run(seed=SEED, R=3000, s=0.5, fee=8.0, delivery='courier', ad_mult=am, params=P3k)
    g = summarize(o)
    adl.append({'ad_mult': am, 'median': g['pct'][50], 'p_lose': g['p_lose'],
                'p_broke': g['p_broke'], 'orders_day': g['orders_delivered_per_day'],
                'peak_cash_p50': g['peak_cash_p50']})
    print('  ad x%.1f med %.0f plose %.2f' % (am, g['pct'][50], g['p_lose']), flush=True)

# ---------- 5. stress tests 3,000 runs, same seed/params as baseline slice ----------
print('== stress tests ==', flush=True)
P2000 = sim.draw(np.random.default_rng(SEED), 2000)
base2000 = sim.run(seed=SEED, R=2000, params=P2000)   # paired baseline slice
bm = float(np.mean(base2000['result']))
v27 = sim.ix(__import__('datetime').date(2027, 2, 14))
m27 = sim.ix(__import__('datetime').date(2027, 5, 9))
feb = lambda a, b: [sim.ix(__import__('datetime').date(2027, 2, a)), sim.ix(__import__('datetime').date(2027, 2, b))]

STRESS = [
    {'name': 'Rented unit (HOA refuses)', 'rented': True},
    {'name': 'Holiday demand 40% / paid 65%', 'hol_scale': 0.4, 'paid_mult': 0.65},
    {'name': 'Viral +170/day Feb 9-14 2027', 'viral': (feb(9, 14)[0], feb(9, 14)[1], 170)},
    {'name': 'Rose prices +50%', 'rose_mult': 1.5},
    {'name': 'Cooler dies Feb 12 2027', 'cooler_kill': (feb(12, 12)[0], feb(12, 12)[1], )},
    {'name': 'Snow Feb 13-14 (60% fail, dem x0.8)', 'force_fail': (feb(13, 14)[0], feb(13, 14)[1], 0.6), 'day_mult': [(feb(13, 14)[0], feb(13, 14)[1], 0.8)]},
    {'name': 'Courier no-shows 15%, cap 12/day Feb 10-14', 'noshow': (feb(10, 14)[0], feb(10, 14)[1], 0.15), 'cap_override': [(feb(10, 14)[0], feb(10, 14)[1], 12)]},
    {'name': 'Ad cost x2.5 for 8 weeks', 'ad_cost_weeks': 8},
    {'name': 'Reputation drops to 0.86 after Valentine 27', 'rep_set': (v27 + 1, 0.86)},
    {'name': 'Price -15% / demand -15%', 'price_mult': 0.85, 'demand_mult': 0.85},
    {'name': 'Fuel +30% / wages +$2', 'fuel_mult': 1.3, 'wage_plus': 2.0},
    {'name': 'Summer demand -35%', 'summer_mult': 0.65},
    {'name': 'Chargebacks 1.5%', 'chargeback': 0.015},
    {"name": "Mother's Day failure (lift ~0)", 'mothers_mult': 0.1},
    {'name': 'Perfect storm', 'demand_mult': 0.70, 'cpc_mult': 1.5, 'shelf_minus': 1.5, 'deliv_mult': 1.4},
]
stress = []
for cfg in STRESS:
    o = sim.run(seed=SEED, R=2000, params=P2000, stress=cfg)
    dm = float(np.mean(o['result']))
    stress.append({'name': cfg['name'], 'median': float(np.median(o['result'])),
                   'mean': dm, 'delta_vs_base_mean': dm - bm,
                   'p_lose': o['p_lose'], 'p_broke': o['p_broke'],
                   'orders_day': o['deliv'].mean() / 731.0,
                   'peak_cash_p50': float(np.median(o['peak_cash']))})
    print('  %-45s med %.0f  d=%+ .0f  pBroke %.2f' % (
        cfg['name'], stress[-1]['median'], stress[-1]['delta_vs_base_mean'],
        stress[-1]['p_broke']), flush=True)

# ---------- 6. break-even grid ----------
print('== break-even ==', flush=True)
be = []
for dm in (1.0, 1.5, 2.0, 3.0, 4.0):
    for cm in (0.5, 1.0, 2.0):
        o = sim.run(seed=SEED, R=2000, params=P2000,
                    stress={'name': 'be', 'demand_mult': dm, 'paid_mult': cm})
        be.append({'demand_mult': dm, 'cpc_mult': cm, 'median': float(np.median(o['result'])),
                   'orders_day': float(o['deliv'].mean() / 731.0), 'p_lose': o['p_lose']})
    print('  dem x%.1f -> ' % dm + ' '.join('%.0f' % b['median'] for b in be[-3:]), flush=True)

# ---------- persist + chart data ----------
np.savez_compressed('out/band.npz',
                    med=np.median(base['daily'], axis=0),
                    lo=np.percentile(base['daily'], 10, axis=0),
                    hi=np.percentile(base['daily'], 90, axis=0))
full = {'baseline': baseline, 'grid': grid, 'ad_ladder': adl,
        'stress': stress, 'breakeven': be,
        'stress_base_mean': bm, 'seed': SEED,
        'runtime_s': time.time() - t_start}
json.dump(full, open('out/results.json', 'w'), indent=1)
print('DONE in %.0fs -> out/results.json' % (time.time() - t_start), flush=True)
