import json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
from datetime import date, timedelta

d = json.load(open('out/results.json'))
z = np.load('out/band.npz')
money = FuncFormatter(lambda v, p: ('-$%.0fk' % (-v / 1000)) if v < 0 else ('$%.0fk' % (v / 1000)))
INK = '#1d2b2a'
ACC = '#0f766e'
BAD = '#b4453c'
GRID = '#e2e0d8'

# ---------- chart 1: bank balance over time ----------
days = np.arange(731)
x = [date(2027, 1, 1) + timedelta(days=int(i)) for i in days]
fig, ax = plt.subplots(figsize=(10.2, 4.6), dpi=160)
ax.fill_between(x, z['lo'], z['hi'], color=ACC, alpha=0.16, lw=0,
                label='middle 80% of runs')
ax.plot(x, z['med'], color=INK, lw=1.9, label='median')
ax.axhline(0, color=BAD, lw=1.1, ls='--', alpha=0.9)
ax.axhline(40000, color='#8a8a78', lw=1.0, ls=':', label='starting cash $40k')
ax.set_ylim(-2000, 48000)
ax.yaxis.set_major_formatter(money)
ax.set_ylabel('Cash balance')
ax.set_title('Bank balance over 24 months — median and middle 80% band', loc='left',
             fontsize=12, fontweight='bold', color=INK)
for a in ('top', 'right'):
    ax.spines[a].set_visible(False)
ax.spines['left'].set_color(GRID)
ax.spines['bottom'].set_color(GRID)
ax.grid(axis='y', color=GRID, lw=0.7)
ax.legend(frameon=False, fontsize=9, loc='lower left')
fig.tight_layout()
fig.savefig('out/cash-band.png')
plt.close(fig)

# ---------- chart 2: stress impacts ----------
st = d['stress']
names = [f"{r['name']}  ({r['delta_vs_base_mean']:+,.0f})" for r in st]
vals = [r['delta_vs_base_mean'] for r in st]
order = np.argsort(vals)
names = [names[i] for i in order]
vals = [vals[i] for i in order]
cols = [BAD if v < -5000 else ('#c98b3a' if v < 0 else ACC) for v in vals]
fig, ax = plt.subplots(figsize=(10.2, 5.6), dpi=160)
ax.barh(names, vals, color=cols, height=0.68)
ax.axvline(0, color=INK, lw=1.0)
ax.xaxis.set_major_formatter(FuncFormatter(lambda v, p: ('%+d k' % (v / 1000)) if v else '0'))
ax.set_xlabel('Change in mean 24-month result vs baseline (dollars)')
ax.set_title('Stress tests — average damage vs baseline (paired seeds)', loc='left',
             fontsize=12, fontweight='bold', color=INK)
for a in ('top', 'right'):
    ax.spines[a].set_visible(False)
ax.grid(axis='x', color=GRID, lw=0.7)
ax.tick_params(axis='y', labelsize=8.5)
fig.tight_layout()
fig.savefig('out/stress-impact.png')
plt.close(fig)
print('charts -> out/cash-band.png, out/stress-impact.png')
