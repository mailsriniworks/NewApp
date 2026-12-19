"""Add run-total medians to out/results.json baseline (for the page)."""
import json
import numpy as np
import sim

R = json.load(open('out/results.json'))
P = sim.draw(np.random.default_rng(R['seed']), 10000)
o = sim.run(seed=R['seed'], R=10000, params=P)


def p50(x):
    return float(np.median(x))


b = R['baseline']
b['fx_p50'] = p50(o['fx'])
b['start_p50'] = p50(o['start'])
b['ads_p50'] = p50(o['ads'])
b['flowers_p50'] = p50(o['flowers_net'])
b['cou_p50'] = p50(o['cou'])
b['deliv_p50'] = p50(o['deliv'])
b['arr_p50'] = p50(o['arr'])
b['pack_p50'] = p50(o['pack'])
b['card_p50'] = p50(o['card'])
b['refd_p50'] = p50(o['refd'] + o['cb'])
b['hel_p50'] = p50(o['hel'])
b['rev_p50'] = p50(o['rev'])
b['profit_p50'] = p50(o['profit'])
json.dump(R, open('out/results.json', 'w'), indent=1)
print('fx %.0f start %.0f ads %.0f flowers %.0f cou %.0f deliv %.0f' % (
    b['fx_p50'], b['start_p50'], b['ads_p50'], b['flowers_p50'], b['cou_p50'], b['deliv_p50']))
print('sum-out %.0f vs rev %.0f' % (
    b['fx_p50'] + b['start_p50'] + b['ads_p50'] + b['flowers_p50'] + b['cou_p50'] +
    b['pack_p50'] + b['card_p50'] + b['refd_p50'] + b['hel_p50'], b['rev_p50']))
