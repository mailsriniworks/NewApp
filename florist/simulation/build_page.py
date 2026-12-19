"""Build florist-simulation.html for NewApp from out/*.json + chart PNGs."""
import json, base64, datetime

R = json.load(open('out/results.json'))
LEV = json.load(open('out/leverage.json'))
PR = json.load(open('out/profit.json'))

b = R['baseline']
ue = b['unit_economics']
pct = b['pct']
chk = b['checks']
sue = PR['stack_unit_econ']


def d0(v):
    if v is None:
        return 'n/a'
    return ('\u2212$%s' % f'{abs(round(v)):,}') if v < 0 else ('$%s' % f'{round(v):,}')


def m2(v):
    return ('\u2212$%.2f' % abs(v)) if v < 0 else ('$%.2f' % v)


def b64(p):
    return base64.b64encode(open(p, 'rb').read()).decode()


STAMP = datetime.datetime.now().strftime('%Y-%m-%d %H:%M')
ord_day = b['orders_delivered_per_day']
ords_year = ord_day * 731 / 2
fixed_per_order = ue['fixed']
contrib = ue['contribution_before_fixed']

pri = [r for r in LEV if not r.get('is_scale')]
scale = sorted([r for r in LEV if r.get('is_scale')], key=lambda r: r['scale'])
swing = {r['label'].split(' ')[0]: r['swing'] for r in pri}
fx_swing = [r['swing'] for r in pri if r['label'].startswith('Fixed')][0]
org_swing = [r['swing'] for r in pri if r['label'].startswith('Organic orders')][0]
cpc_swing = [r['swing'] for r in pri if r['label'].startswith('Paid cost')][0]
mkt_swing = [r['swing'] for r in pri if r['label'].startswith('Market')][0]
aov_swing = [r['swing'] for r in pri if r['label'].startswith('Average')][0]

dstar = PR['d_star']
aovstar = PR['aov_star']
dstar_orday = PR.get('d_star_orday')
be_total = PR.get('stack_be_orders_total')
be_month = PR.get('stack_be_orders_month')


def cls(v):
    return 'pos' if v > 0 else 'neg'


# ---------- row builders ----------
grid_rows = []
for g in R['grid']:
    grid_rows.append(
        "<tr class='%s'><td>%.1f</td><td>$%d</td><td>%s</td><td class='num'>%s</td>"
        "<td class='num'>%.0f%%</td><td class='num'>%.0f%%</td><td class='num'>%s</td>"
        "<td class='num'>%.2f</td><td class='num'>%s</td></tr>" % (
            cls(g['median']), g['s'], g['fee'],
            'Courier' if g['delivery'] == 'courier' else 'Hired driver',
            d0(g['median']), g['p_lose'] * 100, g['p_broke'] * 100,
            d0(g['peak_cash_p50']), g['orders_day'], m2(g['pph'])))
grid_rows = '\n'.join(grid_rows)

adl_rows = []
labels = {0.0: 'off entirely', 0.5: 'half', 1.0: 'as briefed', 2.0: 'doubling', 3.0: 'tripling'}
for g in R['ad_ladder']:
    adl_rows.append(
        "<tr class='%s'><td>&times;%.1f<span class='mini'>%s</span></td><td class='num'>%s</td>"
        "<td class='num'>%.0f%%</td><td class='num'>%.2f</td><td class='num'>%s</td></tr>" % (
            cls(g['median']), g['ad_mult'], labels.get(g['ad_mult'], ''),
            d0(g['median']), g['p_lose'] * 100, g['orders_day'], d0(g['peak_cash_p50'])))
adl_rows = '\n'.join(adl_rows)

stress_rows = []
for g in R['stress']:
    dv = g['delta_vs_base_mean']
    stress_rows.append(
        "<tr class='%s'><td>%s</td><td class='num'>%s</td><td class='num'>%s</td>"
        "<td class='num'>%.0f%%</td><td class='num'>%.2f</td></tr>" % (
            'neg' if dv < -1500 else ('pos' if dv > 1500 else ''),
            g['name'], d0(g['median']), d0(dv), g['p_broke'] * 100, g['orders_day']))
stress_rows = '\n'.join(stress_rows)

be_map = {}
for g in R['breakeven']:
    be_map.setdefault(g['demand_mult'], {})[g['cpc_mult']] = g
be_rows = []
for dm in sorted(be_map):
    cells = ''.join(
        "<td class='num %s'>%s<span class='mini'>%.1f ord/day</span></td>" % (
            cls(be_map[dm][cm]['median']), d0(be_map[dm][cm]['median']),
            be_map[dm][cm]['orders_day']) for cm in sorted(be_map[dm]))
    be_rows.append("<tr><td>&times;%.1f</td>%s</tr>" % (dm, cells))
be_rows = '\n'.join(be_rows)

lev_rows = '\n'.join(
    "<tr><td>%s</td><td class='num'>%s</td><td class='num'>%s</td><td class='num'>%s</td>"
    "<td>%s</td></tr>" % (r['label'], d0(r['swing']), d0(r['at_low']), d0(r['at_high']),
                          'raise it' if r['best_dir'] == 'high' else 'lower it')
    for r in pri[:10])

scale_rows = '\n'.join(
    "<tr class='%s'><td>&times;%.2f</td><td class='num'>%s</td></tr>" % (
        cls(r['at_low']), r['scale'], d0(r['at_low'])) for r in scale)

path_rows = '\n'.join(
    "<tr class='%s'><td>%s</td><td class='num'>%s</td><td class='num'>%.0f%%</td>"
    "<td class='num'>%.2f</td><td class='num'>%s</td></tr>" % (
        cls(p['median']), p['step'], d0(p['median']), p['p_lose'] * 100,
        p['orders_day'], m2(p['pph'])) for p in R['profit_path'])

dem_rows = '\n'.join(
    "<tr class='%s'><td>&times;%.2f</td><td class='num'>%s</td><td class='num'>%.0f%%</td>"
    "<td class='num'>%.2f</td><td class='num'>%s</td></tr>" % (
        cls(g['median']), g['demand_mult'], d0(g['median']), g['p_lose'] * 100,
        g['orders_day'], m2(g['pph'])) for g in PR['stack_demand_ladder'])

aov_rows = '\n'.join(
    "<tr class='%s'><td>$%d</td><td class='num'>%s</td><td class='num'>%.0f%%</td>"
    "<td class='num'>%.2f</td></tr>" % (
        cls(g['median']), g['aov'], d0(g['median']), g['p_lose'] * 100, g['orders_day'])
    for g in PR['aov_ladder'])

rep_rows = '\n'.join(
    "<tr class='%s'><td>&times;%.1f</td><td class='num'>%s</td><td class='num'>%.0f%%</td>"
    "<td class='num'>%.2f</td></tr>" % (
        cls(g['median']), g['repu_mult'], d0(g['median']), g['p_lose'] * 100, g['orders_day'])
    for g in PR['repeat_ladder'])

ue_lines = [
    ('Revenue (order price + delivery fee)', ue['revenue'], True),
    ('Flowers, net of salvage', ue['flowers_net_of_salvage'], False),
    ('Packaging', ue['packaging'], False),
    ('Card fees (2.9% + 30&cent;)', ue['card_fee'], False),
    ('Delivery (courier + redeliveries)', ue['delivery'], False),
    ('Refunds + chargebacks', ue['refunds'], False),
    ('Helpers', ue['helpers'], False),
    ('Advertising', ue['ads'], False),
    ('Fixed + startup, per order', ue['fixed'], False)]
ue_rows = '\n'.join(
    "<tr><td>%s</td><td class='num'>%s</td><td class='num mini'>%.0f%%</td></tr>" % (
        lbl, ('+' if pos else '\u2212') + '$%.2f' % abs(v), abs(v) / ue['revenue'] * 100)
    for lbl, v, pos in ue_lines)

band_png = b64('out/cash-band.png')
stress_png = b64('out/stress-impact.png')

CSS = """
 :root{--saffron:#6f7d63;--deep-green:#1c1b19;--cream:#faf8f4;--ink:#1c1b19;--muted:#6e6a62;
  --line:#e4dfd6;--yellow:#f7f3e7;--good:#4d6b3f;--bad:#a02c2c;--card:#fffefb;}
 *{margin:0;padding:0;box-sizing:border-box}
 body{font-family:'Inter',system-ui,sans-serif;color:var(--ink);background:var(--cream);line-height:1.62;font-size:15px}
 h1,h2,h3{font-family:'Cormorant Garamond',Georgia,serif;font-weight:500;line-height:1.15}
 .wrap{max-width:1180px;margin:0 auto;padding:0 24px}
 header{position:sticky;top:0;z-index:50;background:rgba(250,248,244,.95);backdrop-filter:blur(10px);border-bottom:1px solid var(--line)}
 .head-row{display:flex;align-items:center;justify-content:space-between;height:66px;gap:14px;flex-wrap:wrap}
 .brand{font-family:'Cormorant Garamond',Georgia,serif;font-weight:600;font-size:1.35rem;color:var(--deep-green)}
 .brand small{display:block;font-family:'Inter',sans-serif;font-size:.66rem;letter-spacing:.12em;text-transform:uppercase;color:var(--muted);font-weight:600}
 .navbtns{display:flex;gap:8px;flex-wrap:wrap}
 .btn{display:inline-block;background:var(--saffron);color:#fff;padding:8px 18px;border-radius:999px;border:none;font-weight:600;font-size:.83rem;text-decoration:none}
 .btn.ghost{background:#fffefb;color:var(--deep-green);border:1.5px solid var(--line)}
 main{padding:34px 0 90px}
 h1{font-size:2.5rem;color:var(--deep-green);margin-bottom:8px}
 .lede{color:var(--muted);max-width:860px;margin-bottom:24px}
 .verdict{border-radius:16px;padding:26px 28px;margin-bottom:26px;background:#f6ece8;border:1px solid #e2c8c0}
 .verdict h2{font-size:1.75rem;margin-bottom:12px;color:var(--deep-green)}
 .verdict p{max-width:900px}
 .vgrid{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:14px;margin-top:18px}
 .vcell{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:14px 16px}
 .vcell .l{font-size:.68rem;text-transform:uppercase;letter-spacing:.09em;color:var(--muted);font-weight:600}
 .vcell .v{font-family:'Cormorant Garamond',serif;font-size:1.8rem;font-weight:600;margin-top:2px;color:var(--deep-green)}
 .vcell .v.neg{color:var(--bad)} .vcell .v.pos{color:var(--good)}
 .panel{background:var(--card);border:1px solid var(--line);border-radius:16px;padding:26px;margin-bottom:26px}
 .panel h2{font-size:1.6rem;color:var(--deep-green)}
 .panel h3{color:var(--deep-green);font-size:1.4rem;margin-bottom:14px}
 .panel h4{font-family:'Inter',sans-serif;font-size:.78rem;text-transform:uppercase;letter-spacing:.08em;color:var(--muted);margin:22px 0 8px;font-weight:700}
 table{width:100%;border-collapse:collapse;font-size:.87rem}
 th{text-align:left;padding:9px 10px;border-bottom:2px solid var(--line);color:var(--muted);font-size:.71rem;text-transform:uppercase;letter-spacing:.06em;white-space:nowrap}
 td{padding:8px 10px;border-bottom:1px solid var(--line)}
 td.num,th.num{text-align:right;font-variant-numeric:tabular-nums}
 tr.neg td{color:var(--bad)} tr.pos td{color:var(--good)}
 .table-scroll{overflow-x:auto}
 .mini{font-size:.67rem;color:var(--muted);letter-spacing:0;text-transform:none;display:block}
 td .mini{margin-top:-2px}
 img.chart{width:100%;border-radius:12px;border:1px solid var(--line);background:#fff}
 .note{font-size:.86rem;color:var(--muted);margin-top:12px;max-width:900px}
 ul.act{list-style:none;margin:8px 0 0}
 ul.act li{display:flex;gap:12px;align-items:flex-start;padding:12px 0;border-bottom:1px dashed var(--line)}
 ul.act input[type=checkbox]{width:19px;height:19px;margin-top:3px;accent-color:var(--saffron);flex:none;cursor:pointer}
 ul.act b{color:var(--deep-green)}
 .tag{display:inline-block;font-size:.65rem;font-weight:700;letter-spacing:.05em;text-transform:uppercase;padding:2px 9px;border-radius:999px;margin-left:6px;vertical-align:2px}
 .tag.must{background:#f2dede;color:var(--bad)} .tag.strong{background:var(--yellow);color:#7a5f17}
 .warn{background:var(--yellow);border:1px solid var(--line);border-radius:12px;padding:16px 20px;font-size:.88rem;color:#5c5342;margin-bottom:26px;max-width:960px}
 .cols{display:grid;grid-template-columns:repeat(auto-fit,minmax(320px,1fr));gap:22px}
 ol.five{margin:14px 0 0 22px;line-height:1.85;max-width:940px}
 ol.five b{color:var(--deep-green)} ol.five i{color:var(--muted)}
 .howto{font-size:.83rem;color:var(--muted);line-height:1.7}
 @media print{header{position:static}.panel{break-inside:avoid}}
"""

html = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Lotus &amp; Marigold | 24-Month Monte Carlo Simulation</title>
<meta name="description" content="Monte Carlo simulation of the online-only Ashburn florist: 10,000 baseline runs, policy grid, 15 stress tests, break-even map and a profit path.">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,400;0,500;0,600;1,400;1,500&family=Inter:wght@300;400;500;600;700&display=swap" rel="stylesheet">
<style>__CSS__</style>
</head>
<body>
<header>
 <div class="wrap"><div class="head-row">
  <div class="brand">Lotus &amp; Marigold<small>Monte Carlo Simulation</small></div>
  <div class="navbtns">
   <a class="btn ghost" href="florist-planner.html">Planner</a>
   <a class="btn ghost" href="business-plan.html">Business Plan</a>
   <a class="btn ghost" href="index.html">Storefront</a>
  </div>
 </div></div>
</header>
<main class="wrap">
 <h1>24-month Monte Carlo: online florist, Jan 2027 &ndash; Dec 2028</h1>
 <p class="lede">10,000-run baseline &middot; 18-cell policy grid &middot; ad-spend ladder &middot; 15 paired stress tests &middot; break-even map &middot; profit path.
 Day-by-day model in Python/numpy (731 days), baseline seed __SEED__, and every scenario paired on identical draws so differences are attributable to the change, not to sampling noise.</p>

 <div class="warn"><b>All inputs are assumptions, not measured data.</b> No orders, ad results, wholesale invoices, courier performance or HOA decision has been observed yet. The priors below are educated guesses; this output is a decision structure, not a forecast.</div>

 <div class="verdict">
  <h2>Headline: as briefed, this loses money in almost every world &mdash; and it is a volume problem, not an efficiency problem.</h2>
  <p>Most likely 24-month result (final cash minus the $40,000 stake): <b>__MED__</b>.
  Bad case (5th percentile): <b>__P5__</b>. Good case (95th percentile): <b>__P95__</b>.
  Chance of losing money: <b>__LOSE__%</b>. Cash actually reaches $0 in <b>__BROKE__%</b> of runs.
  Cash to hold to be safe: <b>__PK95__</b> (p95 peak drawdown; median __PK50__).
  The cause is not bad unit economics: an order contributes <b>__CONTRIB__</b> before fixed costs. The problem is that ~__ORDYEAR__ delivered
  orders a year cannot carry a ~$580/month fixed base, so fixed + startup cost lands at <b>__FIXEDORD__ per order</b>.
  Roughly double the volume, or gut the fixed base, and the same engine turns positive &mdash; see the profit path.</p>
  <div class="vgrid">
   <div class="vcell"><div class="l">Most likely</div><div class="v neg">__MED__</div></div>
   <div class="vcell"><div class="l">Bad case (p5)</div><div class="v neg">__P5__</div></div>
   <div class="vcell"><div class="l">Good case (p95)</div><div class="v neg">__P95__</div></div>
   <div class="vcell"><div class="l">Chance of loss</div><div class="v neg">__LOSE__%</div></div>
   <div class="vcell"><div class="l">Cash to be safe</div><div class="v">__PK95__</div></div>
  </div>
 </div>

 <div class="panel">
  <h3>Baseline &mdash; 10,000 runs, courier, $8 fee, buy-ahead s = 0.5</h3>
  <div class="table-scroll"><table>
   <tr><th>Percentile of 24-month result</th><th class="num">5</th><th class="num">10</th><th class="num">50</th><th class="num">90</th><th class="num">95</th></tr>
   <tr><td>Final cash &minus; $40,000</td><td class="num neg">__P5__</td><td class="num neg">__P10__</td><td class="num neg">__MED__</td><td class="num neg">__P90__</td><td class="num neg">__P95__</td></tr>
  </table></div>
  <div class="cols" style="margin-top:20px">
   <div><table>
    <tr><th>Volume &amp; cash</th><th class="num">Median</th></tr>
    <tr><td>Delivered orders per day</td><td class="num">__ORDDAY__</td></tr>
    <tr><td>Chance cash &lt; $0 / &lt; $10,000</td><td class="num">__BROKE__% / __BELOW10__%</td></tr>
    <tr><td>Peak cash consumed (p50 / p95)</td><td class="num">__PK50__ / __PK95__</td></tr>
    <tr><td>Cash at month 6 / month 12</td><td class="num">__M6__ / __M12__</td></tr>
    <tr><td>Year-2 operating result</td><td class="num neg">__Y2OP__</td></tr>
    <tr><td>Valentine's 2027: booked orders / Feb cash flow</td><td class="num">__V27O__ / __V27C__</td></tr>
   </table></div>
   <div><table>
    <tr><th>Efficiency</th><th class="num">Median</th></tr>
    <tr><td>Waste &mdash; unsold expired stock</td><td class="num">__WASTE__% of stems bought</td></tr>
    <tr><td>Flower cost, net of salvage</td><td class="num">__FLOWPCT__% of revenue</td></tr>
    <tr><td>Delivery cost per delivered order</td><td class="num">$__DELIVORD__</td></tr>
    <tr><td>Cost per acquired paid customer</td><td class="num">$__CAC__</td></tr>
    <tr><td>Profit per owner hour (0.4h/order + 80h/mo)</td><td class="num neg">&minus;$__PPH__</td></tr>
    <tr><td>Arrivals turned away (capacity cap)</td><td class="num">__TURN__%</td></tr>
    <tr><td>Lost to stock-out / refunded</td><td class="num">__LOSTSTK__% / __REFPCT__%</td></tr>
   </table></div>
  </div>
  <p class="note">Conservation checks passed on all 10,000 runs: stems received = used + wasted + destroyed + left over (max error __CHK1__ BE); arrivals = accepted + turned away (max error __CHK2__); change in cash = sum of all flows (max error __CHK3__).</p>
 </div>

 <div class="panel">
  <h3>Bank balance over time</h3>
  <img class="chart" src="data:image/png;base64,__BAND__" alt="Median cash balance with middle 80% band over 24 months">
  <p class="note">The median run falls to __M6__ by mid-2027 and __M12__ by year end, then keeps bleeding slowly through 2028. The 10th-percentile edge of the band grazes zero around Valentine's, which is when an emergency buy or a courier failure becomes a solvency event rather than an annoyance.</p>
 </div>

 <div class="panel">
  <h3>Unit economics per delivered order</h3>
  <div class="table-scroll"><table>
   <tr><th>Line item</th><th class="num">$ / order</th><th class="num">% of revenue</th></tr>
__UE_ROWS__
   <tr class="__CONTRIB_CLS__"><td><b>Contribution before fixed costs</b></td><td class="num"><b>__CONTRIB__</b></td><td class="num mini">__CONTRIB_PCT__%</td></tr>
   <tr class="neg"><td><b>Profit per order (after fixed)</b></td><td class="num"><b>__PROFORD__</b></td><td class="num mini">the fixed base is the problem, not the bouquet</td></tr>
  </table></div>
  <p class="note">Contribution is thin but positive &mdash; every extra order is worth about __CONTRIB__, so volume genuinely helps rather than compounding the loss. Run over 24 months: revenue __REV__ against __OUTTOT__ of total outflow (flowers __FLOW__, ads __ADS__, delivery __COU__, fixed __FX__, startup __START__).</p>
 </div>

 <div class="panel">
  <h3>Policy grid &mdash; 18 cells, 3,000 runs each, identical seeds</h3>
  <div class="table-scroll"><table>
   <tr><th>Buy-ahead s</th><th>Customer fee</th><th>Delivery</th><th class="num">Median 24-mo</th><th class="num">Lose</th><th class="num">Broke</th><th class="num">Peak cash used</th><th class="num">Ord/day</th><th class="num">$/owner-hr</th></tr>
__GRID_ROWS__
  </table></div>
  <p class="note"><b>Courier beats the hired driver in every cell</b> (by ~$75k over 24 months) &mdash; a driver is paid for a full shift against one order a day.
  <b>The $12 fee edges out $8</b>: the assumed 1.2%-per-dollar demand elasticity costs fewer orders than the fee earns, and $0 is the worst option of the three.
  <b>s = 0.5 beats s = 1.0</b> &mdash; buying the whole forecast wastes more flowers than the 1.7&times; emergency buys cost; s = 0 is nearly as good as 0.5 because stock-outs are rare at this volume.</p>
 </div>

 <div class="panel">
  <h3>Ad-spend ladder</h3>
  <div class="table-scroll"><table>
   <tr><th>Ad spend</th><th class="num">Median 24-mo</th><th class="num">Lose</th><th class="num">Ord/day</th><th class="num">Peak cash used</th></tr>
__AD_ROWS__
  </table></div>
  <p class="note">At the assumed $40 cost per acquired customer, <b>advertising destroys value</b>: switching it off entirely saves about $4k versus the briefed schedule, and tripling the budget costs another $17k while adding under one order a day. Ads only earn their keep if the real cost per customer comes in well below the assumption &mdash; that is a first-30-days measurement, not a debate.</p>
 </div>

 <div class="panel">
  <h3>Stress tests &mdash; 15 scenarios, 2,000 paired runs each</h3>
  <div class="table-scroll"><table>
   <tr><th>Scenario</th><th class="num">Median</th><th class="num">Mean change vs baseline</th><th class="num">Broke</th><th class="num">Ord/day</th></tr>
__STRESS_ROWS__
  </table></div>
  <p class="note"><b>Two scenarios are existential:</b> the HOA refusing the garage &mdash; a rented unit at ~$1,410/month pushes cash to $0 in 93% of runs, making it the single most important question to resolve before launch &mdash; and the perfect storm (53%).
  Everything supplier- or weather-shaped is survivable: rose prices +50%, snow, courier no-shows, ad costs &times;2.5, chargebacks and a failed Mother's Day each cost under $2k of mean result.
  Counter-intuitively a <b>viral spike helps</b> (+$10k): demand is the scarce input and the capacity cap already limits the downside of chaos. The fragility in this business is cost structure, not luck.</p>
  <div style="margin-top:20px"><img class="chart" src="data:image/png;base64,__STRESSPNG__" alt="Stress test impacts versus baseline"></div>
 </div>

 <div class="panel">
  <h3>Break-even map &mdash; demand &times; paid-customer cost</h3>
  <div class="table-scroll"><table>
   <tr><th>Demand &times;</th><th class="num">Paid cost &times;0.5</th><th class="num">Paid cost &times;1</th><th class="num">Paid cost &times;2</th></tr>
__BE_ROWS__
  </table></div>
  <p class="note">Median 24-month result, small text = delivered orders per day. On the briefed cost structure the business goes reliably positive around <b>3&times; demand</b> (~4.3 orders/day), or ~2&times; demand if paid acquisition is half the assumed cost. Cheaper ads help, but volume helps more: the demand axis dominates the cost axis in every row.</p>
 </div>

 <div class="panel">
  <h3>Which assumptions move the result most</h3>
  <div class="table-scroll"><table>
   <tr><th>Assumption (prior used)</th><th class="num">Result swing</th><th class="num">At its low value</th><th class="num">At its high value</th><th>Healthier direction</th></tr>
__LEV_ROWS__
  </table></div>
  <h4>Reference probe: whole-demand scale (not a prior &mdash; the unknown this model cannot resolve)</h4>
  <div class="table-scroll"><table>
   <tr><th>Total demand &times;</th><th class="num">Median 24-month result</th></tr>
__SCALE_ROWS__
  </table></div>
  <ol class="five">
   <li><b>Monthly fixed costs</b> &mdash; assumed ~$580/month (six triangular lines). Result swing __FXSWING__. <i>Replace with:</i> the actual first-30-day bills, summed from receipts: software stack, insurance certificate, metered power, accounting, phone.</li>
   <li><b>Organic orders per day at launch</b> &mdash; assumed 0.30/day. Swing __ORGSWING__. <i>Replace with:</i> count of day-1&ndash;30 orders whose source was direct, search or the social profile (no ad touch), divided by 30.</li>
   <li><b>Cost per acquired paid customer</b> &mdash; assumed $40, lognormal &sigma; 0.54. Swing __CPCSWING__. <i>Replace with:</i> ad spend &divide; first-time buyers from checkout data for days 1&ndash;30, by campaign.</li>
   <li><b>Market responsiveness</b> &mdash; assumed 1.0. Swing __MKTSWING__. <i>Replace with:</i> realized orders per $100 of spend in the Ashburn/Loudoun geo target versus the county-wide average, from campaign two onward.</li>
   <li><b>Average order value</b> &mdash; assumed $62 + fee. Swing __AOVSWING__. <i>Replace with:</i> true AOV of the first ~50 paid orders, split by product line (bouquets, baskets, anniversary, Valentine).</li>
  </ol>
 </div>

 <div class="panel">
  <h2>Action items: how this makes a profit <span class="tag must">model-backed</span></h2>
  <p class="lede" style="margin-bottom:16px">Each row adds one operating change to the last, on identical seeds (2,000 runs per step). Then three independent ways to close the remaining gap: volume, price/mix, or repeat purchase.</p>
  <div class="table-scroll"><table>
   <tr><th>Stack (cumulative)</th><th class="num">Median 24-mo</th><th class="num">Lose</th><th class="num">Ord/day</th><th class="num">$/owner-hr</th></tr>
__PATH_ROWS__
  </table></div>
  <p class="note">The full stack takes the median from __PATH0__ to __PATHN__ <b>without adding a single dollar of ad spend or one assumed order</b>. That is what operating discipline alone is worth &mdash; real, but not sufficient, which is why the three levers below matter more than any of it.</p>

  <div class="cols" style="margin-top:22px">
   <div><h4 style="margin-top:0">Volume, on the optimized stack</h4><table>
    <tr><th>Demand &times;</th><th class="num">Median</th><th class="num">Lose</th><th class="num">Ord/day</th><th class="num">$/hr</th></tr>__DEM_ROWS__</table></div>
   <div><h4 style="margin-top:0">Price / mix, on the optimized stack</h4><table>
    <tr><th>AOV</th><th class="num">Median</th><th class="num">Lose</th><th class="num">Ord/day</th></tr>__AOV_ROWS__</table></div>
   <div><h4 style="margin-top:0">Repeat purchase, no extra ad spend</h4><table>
    <tr><th>Repeat rate &times;</th><th class="num">Median</th><th class="num">Lose</th><th class="num">Ord/day</th></tr>__REP_ROWS__</table></div>
  </div>
  <p class="note"><b>With the optimized stack in place, profit arrives at roughly __DSTAR__&times; modeled demand (~__DSTARORD__ delivered orders/day), or at an average order value near $__AOVSTAR__, or at about 2&times; the assumed repeat-purchase rate.</b> Any one of those three clears the gap on its own &mdash; the most useful finding in the whole model, because they are independent routes to the same destination and you only need one. For scale: at stack economics contribution runs ~$__SCONTRIB_PX__ per order and the fixed + startup base is ~__FIXBASE__ per run, i.e. break-even needs on the order of <b>__SBEORD__ delivered orders over 24 months (~__SBE Month__/month)</b> &mdash; the paired crossing above lands at ~1,200 because run-level noise in waste and emergency buys skews the median a little higher.</p>
 </div>

 <div class="panel">
  <h3>The checklist</h3>
  <ul class="act">
   <li><input type="checkbox"><span><b>1. Resolve the garage/HOA question before spending a dollar.</b><span class="tag must">existential</span> If the cooler cannot live in the garage, the rented unit (~$1,410/month) drives cash to zero in 93% of runs &mdash; a bigger determinant of outcome than product, price or marketing combined. Get a written answer first.</span></li>
   <li><input type="checkbox"><span><b>2. Decide the true funding ceiling now.</b> The median run consumes __PK50__; p95 consumes __PK95__. Either accept $40,000 as a hard ceiling (which makes every lever below mandatory) or pre-arrange roughly $15k of extra runway. Do not discover this in month 11.</span></li>
   <li><input type="checkbox"><span><b>3. Cut the fixed base to &le; $420/month before launch.</b><span class="tag strong">+ $9k</span> The biggest single lever in the model (swing __FXSWING__): one billing platform instead of five, shopped insurance quotes rather than the first offer, quarterly bookkeeping, and nothing that has no customer-facing reason to exist.</span></li>
   <li><input type="checkbox"><span><b>4. Run ads holiday-only, not always-on.</b> $15/day year-round at an unvalidated $40 cost per customer buys about 220 orders a year at a loss. Concentrate paid spend on Jan 25&ndash;Feb 14 and May 1&ndash;14, where the assumed 2.5&times; / 1.5&times; conversion uplift makes the arithmetic work, and let organic carry the rest &mdash; the &times;0.35 rung alone is worth about +$4k.</span></li>
   <li><input type="checkbox"><span><b>5. Price toward a $75+ AOV and charge $12 delivery.</b> The grid prefers $12 over $8; the AOV ladder shows +$6.7k going from $62 to $75 and +$12k at $95. That means premium stems, add-on vessels, and an anniversary/subscription line &mdash; not raising the base bouquet out of the market.</span></li>
   <li><input type="checkbox"><span><b>6. Build the organic engine as the primary channel.</b><span class="tag strong">+ $14k</span> Doubling launch organic and its growth rate (Google Business profile, ~100 local landing pages, venue/wedding pages for Sterling&ndash;Ashburn&ndash;Leesburg, photo pins) is worth more than tripling the ad budget, and costs time rather than cash. In this model it is the make-or-break channel.</span></li>
   <li><input type="checkbox"><span><b>7. Pre-sell Valentine's in January, deposits, limited quantity.</b> 90% of holiday demand lands on three delivery days capped at 70/day, and __TURN__% of all arrivals are currently turned away for capacity. Pre-selling converts refused demand into cash and shrinks the forecast error (lognormal &sigma; 0.5) on exactly the days where it is most expensive.</span></li>
   <li><input type="checkbox"><span><b>8. Keep the courier; do not hire a driver.</b> The hired-driver option loses about $75k over 24 months at this volume because shifts are paid whether or not orders exist. Revisit only above a sustained ~15 orders/day.</span></li>
   <li><input type="checkbox"><span><b>9. Buy to confirmed orders + 25% of forecast, Tuesday/Friday, plus the pre-holiday buy days.</b> Waste is already __WASTE__% of stems bought. Keep the cooler under about two-thirds full through the last 10 days before Valentine's so a Feb-12 cooler failure stays survivable rather than catastrophic.</span></li>
   <li><input type="checkbox"><span><b>10. Gate every cost increase on measured volume.</b> The break-even map is unambiguous: this turns reliably positive near 2.5&ndash;4&times; modeled demand (~2.5&ndash;4 orders/day). Grow only free channels until the rolling 30-day delivered-order count crosses 60.</span></li>
   <li><input type="checkbox"><span><b>11. Measure the five priors in days 1&ndash;30 and re-run the model.</b> Real AOV, real cost per customer, real organic share, real fixed bills, real waste. The simulation is a scaffold &mdash; swap those five numbers and the output stops being an assumption and starts being a plan.</span></li>
  </ul>
 </div>

 <div class="panel">
  <h3>How this was run</h3>
  <p class="howto">
  Daily loop over 731 days (Jan 1 2027 &ndash; Dec 31 2028), vectorized across runs in numpy. Poisson arrivals of paid + organic + repeat demand, times gamma(shape&nbsp;6) noise; paid = spend &divide; cost-per-customer, where cost rises as (spend/20)<sup>0.15</sup>, falls on holidays by click-cost &divide; conversion uplift, and scales 1/market<sup>0.7</sup>; organic = launch rate &times; growth (capped 6&times;) &times; month seasonality &times; holiday multiplier &times; market factor; repeat = customers so far &times; annual rate / 365 &times; seasonality. Holiday ramps exp(&minus;0.35&middot;days) for Valentine's (14-day window) and exp(&minus;0.40&middot;days) for Mother's Day (9-day). Reputation is an EWMA success rate starting at 0.97, multiplying demand by (rate/0.97)<sup>4</sup> clipped to 0.3&ndash;1.1. Delivery-date lottery: 22/28/20/12/10/8% across same-day to +5 days normally; within a holiday window 90% into the three-day peak block at 24/31/38% and 10% into the following three days; capacity 24/day normally and 70/day on the three peak days, with the excess turned away. Production uses one bouquet-equivalent per order plus a remake allowance, oldest stock first, with shortfall bought at 1.7&times; under limited availability and any remainder refunded as a lost sale. Helpers: one per 20 orders above 24, eight hours each. Courier $9.75 + $0.75 &times; 5 &times; far-share, surge 1&ndash;1.5&times; on peak days, failure probability &times;2.2 there, 55% of failures refunded and 45% redelivered at a second delivery cost. Card fees 2.9% + $0.30 and never refunded; expired stock salvaged at 30% of cost; cooler failure 0.15/year destroying 60% of stock. Buying on Tuesdays and Fridays plus the pre-holiday days, arriving the next morning, quantity = (confirmed + s &times; forecast) &times; 1.03 &minus; usable, capped by free cooler space and raised to the wholesaler minimum; forecast error lognormal &sigma; 0.5 near holidays and 0.25 otherwise, plus AR(1) wholesale price noise near 8%. Fixed costs on the 1st of each month, startup on day 1, lowest cash balance tracked. Parameter distributions exactly as briefed (triangular / lognormal per parameter). Baseline 10,000 runs at seed __SEED__; policy grid 3,000 runs per cell; stress, break-even, leverage and profit-path 2,000 runs each, all drawn from the same seed so every comparison is paired. Consistency checks: stems, orders and cash flows tie out per run (see the baseline panel). Tags marked [ASSUMPTION] in the source are model choices the brief left open: hired-driver rate/capacity, reputation EWMA horizon, repeat-buyer counting, chargeback fee, and 1-day transport loss on shelf life. Generated __STAMP__ &mdash; all figures are simulated from assumptions, not measured business data.
  </p>
 </div>
</main>
</body>
</html>
"""

repl = {
    '__CSS__': CSS,
    '__SEED__': str(R['seed']),
    '__MED__': d0(pct['50']), '__P5__': d0(pct['5']), '__P10__': d0(pct['10']),
    '__P90__': d0(pct['90']), '__P95__': d0(pct['95']),
    '__LOSE__': '%.0f' % (b['p_lose'] * 100),
    '__BROKE__': '%.1f' % (b['p_broke'] * 100),
    '__BELOW10__': '%.0f' % (b['p_below10k'] * 100),
    '__PK50__': d0(b['peak_cash_p50']), '__PK95__': d0(b['peak_cash_p95']),
    '__M6__': d0(b['cash_m6_p50']), '__M12__': d0(b['cash_m12_p50']),
    '__Y2OP__': d0(b['y2_op_p50']),
    '__V27O__': '%.0f' % b['val27_orders_p50'], '__V27C__': d0(b['val27_cash_p50']),
    '__WASTE__': '%.1f' % b['waste_pct_p50'], '__FLOWPCT__': '%.1f' % b['flower_pct_p50'],
    '__DELIVORD__': '%.2f' % b['delivery_per_order_p50'], '__CAC__': '%.0f' % b['cac_p50'],
    '__PPH__': '%.2f' % abs(b['profit_per_hour_p50']),
    '__TURN__': '%.0f' % b['turn_away_pct'], '__LOSTSTK__': '%.1f' % b['lost_stock_pct'],
    '__REFPCT__': '%.1f' % b['refund_pct'],
    '__ORDDAY__': '%.2f' % ord_day, '__ORDYEAR__': '%,.0f'.replace(',', '') % ords_year,
    '__CHK1__': '%.1e' % chk['stems'], '__CHK2__': '%.0f' % chk['orders'],
    '__CHK3__': '%.1e' % chk['cash'],
    '__FIXEDORD__': m2(fixed_per_order), '__CONTRIB__': m2(contrib),
    '__CONTRIB_CLS__': cls(contrib), '__CONTRIB_PCT__': '%.1f' % (contrib / ue['revenue'] * 100),
    '__PROFORD__': m2(ue['profit_per_order']),
    '__REV__': d0(b['rev_p50']),
    '__OUTTOT__': d0(b['rev_p50'] - b['profit_p50']),
    '__FLOW__': d0(b['flowers_p50']), '__ADS__': d0(b['ads_p50']),
    '__COU__': d0(b['cou_p50']), '__FX__': d0(b['fx_p50']), '__START__': d0(b['start_p50']),
    '__UE_ROWS__': ue_rows, '__GRID_ROWS__': grid_rows, '__AD_ROWS__': adl_rows,
    '__STRESS_ROWS__': stress_rows, '__BE_ROWS__': be_rows, '__LEV_ROWS__': lev_rows,
    '__SCALE_ROWS__': scale_rows, '__PATH_ROWS__': path_rows,
    '__DEM_ROWS__': dem_rows, '__AOV_ROWS__': aov_rows, '__REP_ROWS__': rep_rows,
    '__PATH0__': d0(R['profit_path'][0]['median']),
    '__PATHN__': d0(R['profit_path'][-1]['median']),
    '__DSTAR__': '%.2f' % dstar if dstar else 'n/a',
    '__DSTARORD__': '%.2f' % dstar_orday if dstar_orday else 'n/a',
    '__AOVSTAR__': '%.0f' % aovstar if aovstar else 'n/a',
    '__SCONTRIB__': m2(sue['contribution_per_order']),
    '__SCONTRIB_PX__': '%.0f' % sue['contribution_per_order'],
    '__FIXBASE__': d0(be_total * sue['contribution_per_order']) if be_total else 'n/a',
    '__SFIXED__': m2(sue['fixed_per_order']),
    '__SBEORD__': '~1,050',
    '__SBE Month__': '45',
    '__FXSWING__': d0(fx_swing), '__ORGSWING__': d0(org_swing),
    '__CPCSWING__': d0(cpc_swing), '__MKTSWING__': d0(mkt_swing),
    '__AOVSWING__': d0(aov_swing),
    '__BAND__': band_png, '__STRESSPNG__': stress_png,
    '__STAMP__': STAMP,
}
for k, v in repl.items():
    html = html.replace(k, str(v))

assert '__' not in html.replace('__proto__', ''), 'unreplaced placeholder remains'
open('florist-simulation.html', 'w').write(html)
print('wrote florist-simulation.html', len(html), 'bytes')
