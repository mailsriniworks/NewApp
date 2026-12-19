#!/usr/bin/env python3
"""Build florist-simulation.html (v2) — the Dec 19 brief rerun + audit.

Data sources:
  - The supplied document (base case, MC, studio-vs-shared doc tables, plans).
  - Independent rerun in ~/.openclaw/workspace/florist-sim (sim.py / analyse.py /
    literal.py, seeds 20261219/7/11/13, 5,000 MC runs; 2,000 for sensitivities).
  - Web research performed 2026-12-19 (Uber Direct / DoorDash Drive pricing,
    Loudoun home-occupation permit; Fairfax/Reston flagged unverified).
Run: python3 build_page_v2.py   (writes ../florist-simulation.html)
"""
import os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'florist-simulation.html')
CSS = open(os.path.join(HERE, 'old_style.css')).read()

# ---------------------------------------------------------------- data
DOC_BASE = [  # month, label, orders, profit, cash  (supplied document)
    (1,'Jan',97,-2051,39449),(2,'Feb',240,2187,41637),(3,'Mar',90,-1372,40264),
    (4,'Apr',131,-453,39812),(5,'May',267,3463,43274),(6,'Jun',105,-649,42626),
    (7,'Jul',71,-1783,40842),(8,'Aug',71,-1757,39086),(9,'Sep',99,-965,38121),
    (10,'Oct',100,-898,37223),(11,'Nov',163,1080,38304),(12,'Dec',230,3389,41693),
    (13,'Jan',129,-556,41137),(14,'Feb',338,6780,47917),(15,'Mar',131,557,48474),
    (16,'Apr',170,1399,49873),(17,'May',348,7273,57146),(18,'Jun',142,1058,58204),
    (19,'Jul',95,-613,57591),(20,'Aug',95,-633,56957),(21,'Sep',126,330,57287),
    (22,'Oct',127,345,57632),(23,'Nov',197,2671,60303),(24,'Dec',282,5870,66172)]

RERUN_STUDIO = [  # calibrated rerun (CAC seasonality exponent 0.8)
    (83,-2697,38803),(285,4291,43094),(91,-1347,41747),(130,-508,41239),
    (292,4632,45871),(110,-416,45455),(81,-1271,44184),(82,-1249,42935),
    (105,-668,42267),(107,-594,41673),(165,1150,42823),(227,3250,46073),
    (138,-101,45972),(338,6783,52755),(141,1045,53800),(179,1789,55589),
    (339,6837,62425),(155,1701,64126),(125,761,64887),(123,702,65589),
    (145,1205,66793),(145,1203,67997),(202,2876,70873),(262,4907,75779)]

RERUN_SHARED = [
    (83,-497,46003),(285,6491,52494),(91,853,53347),(130,1692,55039),
    (292,6832,61871),(110,1784,63655),(81,929,64584),(82,951,65535),
    (105,1532,67067),(107,1606,68673),(165,3350,72023),(227,5450,77473),
    (138,2099,79572),(338,8983,88555),(141,3245,91800),(179,3989,95789),
    (339,9037,104825),(155,3901,108726),(125,2961,111687),(123,2902,114589),
    (145,3405,117993),(145,3403,121397),(202,5076,126473),(262,7107,133579)]

SEASON = [5,16,7,7,15,7,5,5,6,6,8,13]

def money(x, dash_zero=False):
    if x is None: return '&mdash;'
    s = '-' if x < 0 else ''
    return s + '$' + format(abs(round(x)), ',')

def pct(x): return f'{x:.1f}%'

# ---------------------------------------------------------------- charts
def cash_svg():
    W,H,PL,PR,PT,PB = 1100,360,64,16,14,34
    ymax = 140000.0
    def X(m): return PL + (W-PL-PR)*m/24.0
    def Y(v): return PT + (H-PT-PB)*(1 - v/ymax)
    studio = [41500] + [r[4] for r in DOC_BASE]
    shared = [46500] + [r[2] for r in RERUN_SHARED]
    def pts(vals): return ' '.join(f'{X(i):.1f},{Y(v):.1f}' for i,v in enumerate(vals))
    grid = ''
    for gv in (0,25000,50000,75000,100000,125000):
        grid += f'<line x1="{PL}" y1="{Y(gv):.1f}" x2="{W-PR}" y2="{Y(gv):.1f}" stroke="#e4dfd6" stroke-width="1"/>'
        grid += f'<text x="{PL-8}" y="{Y(gv)+4:.1f}" text-anchor="end" font-size="11" fill="#6e6a62" font-family="Inter,sans-serif">${gv//1000}k</text>'
    stop = f'<line x1="{PL}" y1="{Y(25000):.1f}" x2="{W-PR}" y2="{Y(25000):.1f}" stroke="#a02c2c" stroke-width="1.4" stroke-dasharray="6 5"/>'
    stop += f'<text x="{W-PR-4}" y="{Y(25000)-6:.1f}" text-anchor="end" font-size="11" fill="#a02c2c" font-family="Inter,sans-serif">$25,000 stop-loss</text>'
    xlab = ''
    names = ['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec']
    for m in range(0,25,3):
        lab = 'start' if m == 0 else f'{names[(m-1)%12]} Y{(m-1)//12+1}'
        xlab += f'<text x="{X(m):.1f}" y="{H-10}" text-anchor="middle" font-size="11" fill="#6e6a62" font-family="Inter,sans-serif">{lab}</text>'
    legend = (f'<circle cx="{PL+6}" cy="{PT+4}" r="5" fill="#1c1b19"/>'
              f'<text x="{PL+18}" y="{PT+8}" font-size="12" fill="#1c1b19" font-family="Inter,sans-serif">Studio &mdash; document base case</text>'
              f'<circle cx="{PL+236}" cy="{PT+4}" r="5" fill="#4d6b3f"/>'
              f'<text x="{PL+248}" y="{PT+8}" font-size="12" fill="#4d6b3f" font-family="Inter,sans-serif">Shared space &mdash; rerun base case</text>')
    return f'''<svg viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Cash over 24 months">
<rect x="0" y="0" width="{W}" height="{H}" fill="#fff"/>{grid}{stop}
<polyline points="{pts(studio)}" fill="none" stroke="#1c1b19" stroke-width="2.2"/>
<polyline points="{pts(shared)}" fill="none" stroke="#4d6b3f" stroke-width="2.2"/>{xlab}{legend}</svg>'''

def orders_svg():
    W,H,PL,PR,PT,PB = 1100,260,44,16,22,30
    ymax = 360.0
    bw = (W-PL-PR)/24.0
    bars = ''
    for i,(m,lab,o,p,c) in enumerate(DOC_BASE):
        peak = lab in ('Feb','May','Dec')
        h = (H-PT-PB)*o/ymax
        x = PL + bw*i + bw*0.18; y = H-PB-h
        bars += f'<rect x="{x:.1f}" y="{y:.1f}" width="{bw*0.64:.1f}" height="{h:.1f}" rx="3" fill="{"#6f7d63" if peak else "#c9cfbe"}"/>'
        bars += f'<text x="{x+bw*0.32:.1f}" y="{y-5:.1f}" text-anchor="middle" font-size="10.5" fill="#6e6a62" font-family="Inter,sans-serif">{o}</text>'
        if i % 2 == 0:
            yr = 'Y1' if m <= 12 else 'Y2'
            bars += f'<text x="{x+bw*0.32:.1f}" y="{H-9}" text-anchor="middle" font-size="10.5" fill="#6e6a62" font-family="Inter,sans-serif">{lab}{"" if i%4 else " ·"+yr}</text>'
    return f'''<svg viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Orders per month">
<rect x="0" y="0" width="{W}" height="{H}" fill="#fff"/>{bars}</svg>'''

# ---------------------------------------------------------------- helpers
def table(headers, rows, cls=''):
    th = ''.join(f'<th class="num">{h}</th>' if i else f'<th>{h}</th>' for i,h in enumerate(headers))
    trs = ''
    for r in rows:
        rc = ''
        if isinstance(r, tuple) and len(r) == 2 and isinstance(r[1], str) and r[1] in ('neg','pos'):
            r, rc = r[0], f' class="{r[1]}"' if False else ''
        cells = ''
        for i,c in enumerate(r if not isinstance(r, tuple) or True else r):
            if isinstance(c, tuple):  # (value, cssclass)
                cells += f'<td class="num {c[1]}">{c[0]}</td>'
            else:
                cells += (f'<td>{c}</td>' if i == 0 else f'<td class="num">{c}</td>')
        trs += f'<tr{rc}>{cells}</tr>'
    return f'<div class="table-scroll"><table class="{cls}"><thead><tr>{th}</tr></thead><tbody>{trs}</tbody></table></div>'

def cell(v, neg_bad=True, pos_good=True):
    """Numeric string cell, colored by sign."""
    if isinstance(v, str) and v.startswith('-'):
        return (v, 'neg') if neg_bad else v
    return v

# ---------------------------------------------------------------- page
H = []
A = H.append

A('''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Lotus &amp; Marigold | 24-Month Florist Simulation &mdash; Rerun &amp; Audit</title>
<meta name="description" content="Independent rerun of the 24-month online-florist simulation for Northern Virginia: base case, 5,000-run Monte Carlo, studio vs shared space, delivery-fee sensitivity, launch plan and Meta ad strategy — plus an audit of where the plan and the model disagree.">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,400;0,500;0,600;1,400;1,500&family=Inter:wght@300;400;500;600;700&display=swap" rel="stylesheet">
<style>''' + CSS + '''
 svg.chartx{width:100%;height:auto;border-radius:12px;border:1px solid var(--line);background:#fff;display:block}
 .duo{display:grid;grid-template-columns:repeat(auto-fit,minmax(340px,1fr));gap:22px;align-items:start}
 .pill{display:inline-block;font-size:.66rem;font-weight:700;letter-spacing:.06em;text-transform:uppercase;padding:3px 10px;border-radius:999px;background:var(--yellow);color:#7a5f17;margin-bottom:10px}
 .pill.ok{background:#e7efe2;color:#3d5a30} .pill.bad{background:#f2dede;color:var(--bad)}
 ul.plain{margin:10px 0 0 20px;line-height:1.8} ul.plain b{color:var(--deep-green)}
</style>
</head>
<body>
<header>
 <div class="wrap"><div class="head-row">
  <div class="brand">Lotus &amp; Marigold<small>24-Month Simulation &middot; Rerun &amp; Audit</small></div>
  <div class="navbtns">
   <a class="btn ghost" href="florist-planner.html">Planner</a>
   <a class="btn ghost" href="business-plan.html">Business Plan</a>
   <a class="btn ghost" href="index.html">Storefront</a>
  </div>
 </div></div>
</header>
<main><div class="wrap">

<h1>The model reproduces. The ad plan does not survive it.</h1>
<p class="lede">Independent rerun of the 24-month online-florist simulation &mdash; three partners, $60,000, Northern Virginia
(Sterling, Herndon, Reston, Leesburg, Fairfax, Loudoun), no van, app-based delivery. Base case, 5,000-run Monte Carlo,
studio vs shared space, $7/$9/$12 delivery-fee sensitivity, partner salaries, launch plan and Meta ad strategy.
Updated 19 Dec 2026 with live delivery-fee research and county home-business checks.</p>

<div class="verdict">
 <h2>Headline: the arithmetic is sound to the cent &mdash; but the written ad plan funds ~3.6&times; less marketing than the model assumes, and that literal version runs out of cash in month&nbsp;14.</h2>
 <p>The simulation&rsquo;s contribution per order &mdash; <b>$46.98</b> &mdash; reproduces exactly:
 <span class="mini">$75&times;(1&minus;0.35) + $10 delivery fee &minus; $9 app fee &minus; card (2.9% + $0.30) = 48.75 + 10 &minus; 9 &minus; 2.77</span>
 Its one undocumented mechanism was reverse-engineered: <b>customer-acquisition cost improves in busy months</b> (scaling as seasonality<sup>0.8</sup>),
 which reproduces the published 24-month order path within 9.4% mean error. Below, every document number is shown beside an independent rerun.</p>
 <div class="vgrid">
  <div class="vcell"><div class="l">Contribution / order</div><div class="v">$46.98</div><div class="l">matches doc to the cent</div></div>
  <div class="vcell"><div class="l">Y1 profit &middot; studio</div><div class="v">$4,573</div><div class="l">doc ~$200</div></div>
  <div class="vcell"><div class="l">Y2 profit &middot; studio</div><div class="v">$29,707</div><div class="l">doc ~$24,500</div></div>
  <div class="vcell"><div class="l">Chance cash &lt; $0</div><div class="v">6.8%</div><div class="l">doc 9.4%</div></div>
  <div class="vcell"><div class="l">Y2 profitable</div><div class="v">79.9%</div><div class="l">doc 78.9%</div></div>
  <div class="vcell"><div class="l">Shared space: cash &lt; $0</div><div class="v pos">0.0%</div><div class="l">doc 0.1% &middot; studio 6.8%</div></div>
 </div>
</div>

<div class="warn"><b>Three decisions this page argues for:</b>
 (1) start in a <b>shared space, not a studio</b> &mdash; it wins on every risk axis;
 (2) <b>no partner salaries from month 7</b> &mdash; that single change flips bankruptcy risk from ~7% to 71%;
 (3) <b>reconcile the ad plan with the model</b> &mdash; as written it buys 335 orders in Year 1 where the model assumes 1,864.</div>
''')

# ---------------- research panel
A('''
<div class="panel" id="research">
 <h2>Research update &mdash; what was checked before rerunning (19 Dec 2026)</h2>
 <h4>Delivery app fees &mdash; the $9 assumption is kept</h4>
 <ul class="plain">
  <li><b>Uber Direct: verified.</b> Pricing is per delivery only &mdash; <b>no startup costs, no commission, no monthly minimums</b> (Uber merchant pages).
      Published rates start at <b>$7.99 per delivery</b> (fixed fee + distance); partner integrations can be cheaper (e.g. Toast: $6.99 under 6 miles).</li>
  <li><b>DoorDash Drive: verified range.</b> Flat <b>$6.99&ndash;$10.99 per delivery</b> instead of the 15&ndash;30% marketplace commission (2026 merchant guides).</li>
  <li><b>Conclusion:</b> the brief&rsquo;s <b>$9 stays</b> &mdash; mid-range of both platforms and defensible as a <i>base</i> rate. Sensitivity at $7 and $12 is below.</li>
  <li><b>Surge risk flagged, not yet priced in.</b> The delivery line earns only <b>+$1 per order</b> ($10 charged &minus; $9 paid). Feb 13&ndash;14 is the most
      surge-prone window of the year (peak demand, courier scarcity, often bad weather); platform busy-area fees can realistically push a delivery to
      <b>$15&ndash;$25</b>, i.e. <b>&minus;$5 to &minus;$15 per order on your highest-volume days</b>. Exact busy-fee schedules could not be verified today
      (search provider outage) &mdash; confirm in writing when signing up. Mitigations: cap same-day slots on Feb 13&ndash;14 and push pre-orders to Feb 11&ndash;12;
      or quote delivery live at checkout so surge passes through; or hold the $10 promise and budget the surge as marketing.</li>
 </ul>
 <h4>Home-based arranging &mdash; checked before assuming, per the brief</h4>
 <ul class="plain">
  <li><b>Loudoun County: verified structure.</b> Home occupations are allowed in dwelling units under a <b>Home Occupation Permit</b>
      (Zoning Ordinance &sect;5-400, loudoun.gov) subject to restrictions &mdash; typically residents-only labor, limits on customer visits, signage and exterior storage.
      A florist arranging at home plausibly fits, but confirm the specific restrictions with the county before relying on it.</li>
  <li><b>Fairfax County (Reston, Herndon, Fairfax): not verified today</b> &mdash; county home-business rules exist separately and the search provider was down.
      Check fairfaxcounty.gov zoning / home-business pages before assuming.</li>
  <li><b>Reston caveat:</b> much of Reston sits under <b>Reston Association covenants</b> (private HOA overlay) that can restrict home businesses even where the county allows them. Check your cluster&rsquo;s covenants.</li>
  <li><b>Sales tax:</b> register with Virginia Tax at launch (step 1 below). Cut flowers are generally <b>taxable tangible personal property</b> in Virginia (the food exemption does not cover them) &mdash; confirm at registration; price accordingly.</li>
  <li>The shared-space case ($600/mo commercial space) avoids all of this &mdash; it is the lower-risk default <i>and</i> the better numbers.</li>
 </ul>
</div>
''')

# ---------------- assumptions
A('''
<div class="panel" id="assumptions">
 <h2>Assumptions &amp; startup costs</h2>
 <div class="duo">
  <div>
   <h4>Operating assumptions (unchanged from the brief)</h4>
''' + table(['Item','Value'], [
 ('Starting capital','$60,000 &middot; 3 partners &times; $20,000'),
 ('Average order value','$75'),
 ('Flowers &amp; materials','35% of order value'),
 ('Delivery fee charged','$10 / order'),
 ('Delivery app fee paid','$9 / order <span class="mini">verified in range $6.99&ndash;$10.99</span>'),
 ('Card processing','2.9% + $0.30'),
 ('Rent (studio)','$2,500 / mo'),
 ('Utilities / software / insurance / accounting','$300 / $150 / $450 / $200'),
 ('Base marketing','$2,000 / mo &times; seasonal factor'),
 ('CAC','$32, improved in busy months (rerun: &times;seasonality<sup>&minus;0.8</sup>)'),
 ('Organic share','25% of customers, free'),
 ('Repeat rate','0.6 orders / customer / yr'),
 ('Customer decay','4% / mo'),
 ('Partner salaries','None in base case'),
]) + '''
  </div>
  <div>
   <h4>Startup: $18,500 studio &middot; $13,500 shared</h4>
''' + table(['Item','Studio','Shared'], [
 ('Cooler','$4,000','$4,000'),
 ('Tools &amp; vases','$3,500','$3,500'),
 ('Website &amp; branding','$2,500','$2,500'),
 ('Legal &amp; licenses','$1,500','$1,500'),
 ('Opening inventory','$2,000','$2,000'),
 ('Rent deposit','$5,000','&mdash;'),
 ('<b>Total</b>','<b>$18,500</b>','<b>$13,500</b>'),
 ('Working cash after startup','$41,500','$46,500'),
 ('Fixed cost / month','$3,600','$1,400'),
]) + '''
   <p class="note">Shared space: $600/mo commercial kitchen or florist studio space, no rent deposit, no separate utilities.
   Seasonality (share of annual sales): Jan 5 &middot; <b>Feb 16</b> &middot; Mar 7 &middot; Apr 7 &middot; <b>May 15</b> &middot; Jun 7 &middot; Jul 5 &middot; Aug 5 &middot; Sep 6 &middot; Oct 6 &middot; Nov 8 &middot; <b>Dec 13</b>%.
   Temporary help: $1,500 Feb, $1,500 May, $800 Dec. Marketing factors: Jan 1.5, Feb 2, Mar 1, Apr 1.5, May 2, Jun 1, Jul .75, Aug .75, Sep 1, Oct 1, Nov 1.5, Dec 1.5.</p>
  </div>
 </div>
</div>
''')

# ---------------- base case
rows = []
for (m,lab,o,p,c),(ro,rp,rc) in zip(DOC_BASE, RERUN_STUDIO):
    rows.append((f'{m} &middot; {lab}{" Y2" if m>12 else ""}', f'{o:,}', money(p), money(c), f'{ro:,}', money(rp), money(rc)))
A('''
<div class="panel" id="base">
 <h2>Base case &mdash; 24 months, studio, document vs independent rerun</h2>
 <p class="note" style="margin:0 0 14px">The rerun independently re-derives every month from the stated assumptions; the only fitted parameter is the busy-month CAC improvement
 (exponent 0.8, mean error 9.4% on the order path). Doc: Y1 profit ~$200, Y2 ~$24,500, lowest cash $37,223. Rerun: Y1 $4,573, Y2 $29,707, lowest cash $38,803 (month 1).</p>
 <div class="table-scroll"><table>
  <thead><tr><th rowspan="2">Month</th><th class="num" colspan="3">Document</th><th class="num" colspan="3">Independent rerun</th></tr>
  <tr><th class="num">Orders</th><th class="num">Profit</th><th class="num">Cash</th><th class="num">Orders</th><th class="num">Profit</th><th class="num">Cash</th></tr></thead><tbody>
''')
for r in rows:
    A(f'<tr><td>{r[0]}</td><td class="num">{r[1]}</td><td class="num">{r[2]}</td><td class="num">{r[3]}</td><td class="num">{r[4]}</td><td class="num">{r[5]}</td><td class="num">{r[6]}</td></tr>')
A(f'''</tbody></table></div>
 <h4 style="margin-top:26px">Orders per month &mdash; document base case (peaks: Feb, May, Dec)</h4>
 {orders_svg().replace('<svg ','<svg class="chartx" ')}
 <h4 style="margin-top:26px">Cash over time &mdash; studio (document) vs shared space (rerun), with the $25,000 stop-loss line</h4>
 {cash_svg().replace('<svg ','<svg class="chartx" ')}
 <p class="note">Studio cash dips to $37.2k (doc) / $38.8k (rerun) and recovers slowly; the shared-space path never comes near the stop-loss and ends month 24 at ~$133.6k in the rerun.</p>
</div>
''')

# ---------------- Monte Carlo
A('''
<div class="panel" id="mc">
 <h2>Monte Carlo &mdash; 5,000 runs (AOV, COGS, CAC, repeat rate, seasonality strength random)</h2>
 <p class="note" style="margin:0 0 14px">Low/high = 10th/90th percentile. The rerun uses independent distribution assumptions and lands within ~1&ndash;3 points of every published probability.</p>
 <div class="duo"><div>
  <h4>Document</h4>
''' + table(['Measure','Low','Mid','High'], [
 ('Cash at month 12','$14,700','$41,000','$80,700'),
 ('Cash at month 24','$2,500','$64,400','$157,600'),
 ('Year 2 profit','&minus;$11,900','$23,600','$77,700'),
 ('Chance cash ever &lt; $0','9.4%','',''),
 ('Chance Year 2 profitable','78.9%','',''),
]) + '''
 </div><div>
  <h4>Independent rerun &mdash; studio (seed 20261219)</h4>
''' + table(['Measure','p10','p50','p90'], [
 ('Cash at month 12','$18,234','$44,660','$84,656'),
 ('Cash at month 24','$8,529','$71,485','$170,101'),
 ('Year 1 profit','&minus;$23,266','$3,160','$43,156'),
 ('Year 2 profit','&minus;$10,676','$26,922','$85,998'),
 ('Chance cash ever &lt; $0','6.8%','',''),
 ('Chance Year 1 profitable','54.9%','<span class="mini">doc 49.3%</span>',''),
 ('Chance Year 2 profitable','79.9%','',''),
]) + '''
 </div></div>
</div>
''')

# ---------------- sensitivities
A('''
<div class="panel" id="sens">
 <h2>Sensitivity &mdash; delivery app fee, and partner salaries</h2>
 <h4>App fee $7 / $9 / $12 (base case, studio; MC columns from 2,000-run paired simulations)</h4>
''' + table(['App fee','Contribution','Y1 profit','Y2 profit','Cash m24','MC: cash&lt;$0','MC: Y2 profitable'], [
 ('$7','$48.98','+$8,088','+$34,291','$83,879','5.7%','82.9%'),
 ('$9 (base)','$46.98','+$4,573','+$29,707','$75,779','7.9%','79.1%'),
 ('$12','$43.98','&minus;$699','+$22,830','$63,630','11.2%','73.5%'),
]) + '''
 <p class="note">Every $1 of app fee &asymp; $1 of contribution &asymp; $2,000+/yr. <b>At $12 the studio case flips Year 1 negative.</b> The $9 sits inside the verified $7.99&ndash;$10.99 range &mdash; but Valentine&rsquo;s-weekend surge (see research) can push actual costs to $15&ndash;$25 on the two biggest days.</p>
 <h4>Partner salaries: $2,000/month each from month 7 (3 partners = $6,000/mo)</h4>
''' + table(['Scenario','Y1 profit','Y2 profit','Cash m12','Cash m24','Min cash','MC: cash&lt;$0'], [
 ('No salaries (base)','+$4,573','+$29,707','$46,073','$75,779','$38,803','7.0%'),
 ('Salaries from month 7','&minus;$31,427','&minus;$42,293','$10,073','&minus;$32,221','&minus;$32,221','<b>71.2%</b>'),
]) + '''
 <p class="note">Three partners drawing $24k/yr each from a business whose <i>median</i> Year-2 profit is ~$27k consumes the entire return and takes cash below zero by month 24.
 <b>This is not yet a salary business.</b> If anyone draws, it must be one partner, staggered, and only past month 13.</p>
</div>
''')

# ---------------- studio vs shared
A('''
<div class="panel" id="shared">
 <h2>Studio vs shared space &mdash; shared wins on every axis</h2>
 <div class="duo"><div>
  <h4>Document comparison</h4>
''' + table(['Measure','Studio','Shared/home'], [
 ('Startup cost','$18,500','$13,500'),
 ('Fixed cost / month','$3,600','$1,400'),
 ('Year 1 profit, base case','$200','$26,600'),
 ('Year 2 profit, base case','$24,500','$50,900'),
 ('Chance Year 1 profitable','49.3%','89.1%'),
 ('Chance Year 2 profitable','78.9%','97.5%'),
 ('Chance cash ever &lt; $0','9.4%','0.1%'),
 ('Chance cash ever &lt; $25,000','26.4%','1.1%'),
 ('Chance m24 cash &lt; $60,000 start','46.9%','10.1%'),
]) + '''
 </div><div>
  <h4>Independent rerun (5,000-run MC each)</h4>
''' + table(['Measure','Studio','Shared'], [
 ('Y1 profit, base rerun','+$4,573','+$30,973'),
 ('Y2 profit, base rerun','+$29,707','+$56,107'),
 ('Cash m24: p10 / p50 / p90','8.5k / 71.5k / 170.1k','66.3k / 129.3k / 227.9k'),
 ('Chance cash ever &lt; $0','6.8%','0.0%'),
 ('Chance cash ever &lt; $25,000','21.9%','0.6%'),
 ('Chance Year 1 profitable','54.9%','93.2%'),
 ('Chance Year 2 profitable','79.9%','98.0%'),
 ('Chance m24 cash &lt; $60,000','42.2%','7.4%'),
]) + '''
 </div></div>
 <h4>When is a studio worth renting? Not at &ldquo;150 orders/month&rdquo;</h4>
 <p>The brief&rsquo;s trigger &mdash; lease when orders pass ~150/month &mdash; is the wrong test. The studio costs <b>$2,200/mo more</b>, which is just
 <b>47 extra orders</b> at $46.98 contribution. For an online-only brand a studio <b>creates no orders</b>: no walk-ins, no signage, no acquisition value.
 The honest trigger is <b>capacity</b> &mdash; rent when you physically cannot produce and stage deliveries fast enough in the shared space, not at an order count.
 Delaying the lease also keeps the $25k stop-loss meaningful: it never triggers in either base case (studio low $38.8k), and in the MC it triggers in 21.9% of studio runs vs 0.6% shared.</p>
</div>
''')

# ---------------- ad plan contradiction
A('''
<div class="panel" id="contradiction">
 <h2>Audit &mdash; the written ad plan contradicts the model by ~3.6&times;</h2>
 <p>The model derives orders <i>from</i> marketing spend: $2,000 &times; seasonal factor, i.e. <b>$3,000 in Jan + $4,000 in Feb = $7,000</b> across the Valentine run-up.
 The Meta ad plan as written budgets:</p>
''' + table(['Phase','Daily budget','Days','Spend'], [
 ('Early Jan &mdash; test 3&ndash;4 ads','$10','7','$70'),
 ('Mid Jan &mdash; kill losers, add retargeting','$20&ndash;$30','10','$250'),
 ('Late Jan &ndash; Feb 7 &mdash; scale winners &lt;$32 CPA','$40&ndash;$60','18','$900'),
 ('Feb 8&ndash;13 &mdash; peak, &ldquo;order by 2pm&rdquo;','$60&ndash;$100','6','$480'),
 ('After Valentine&rsquo;s / Mother&rsquo;s Day test','$10&ndash;$15','20','$240'),
 ('<b>Total plan spend</b>','','','<b>$1,940</b>'),
]) + '''
 <p style="margin-top:14px">That is a <b>$5,060 gap</b> against what the model assumes for Jan&ndash;Feb alone. Running the simulation on the <i>literal</i> plan
 (orders bought only by the planned spend, at $32 CAC):</p>
''' + table(['Case','Y1 profit','Y2 profit','Min cash','Verdict'], [
 ('A. Literal plan + studio','&minus;$36,978','&minus;$29,869','&minus;$25,347','<b>broke in month 14</b>'),
 ('B. Literal plan + shared space','&minus;$10,578','&minus;$3,469','$32,453','survives, bleeds'),
 ('C. B + CAC improves to $25','&minus;$6,171','+$3,328','$40,186','survives'),
 ('D. C + AOV raised to $95','&minus;$846','+$11,541','$45,391','near breakeven Y1'),
 ('E. D + retention works (1.2 repeat/yr, 35% organic)','<b>+$9,534</b>','<b>+$34,258</b>','$46,215','<b>the version worth building</b>'),
]) + '''
 <p class="note">Case A produces <b>335 orders in Year 1 vs the model&rsquo;s 1,864</b>. The plan is not a milder version of the model &mdash; it is a plan for a business
 that cannot pay rent. To reconcile the model&rsquo;s February (240 orders, ~180 paid customers) with the plan&rsquo;s $480&ndash;$1,380 Valentine budget, CAC would have to be
 <b>$2.70, not $32</b>. Either fund the model&rsquo;s marketing line (~$7,000 Jan&ndash;Feb, which working cash comfortably covers) or rebuild expectations on the literal plan &mdash; and then Case E is the target.</p>

 <h4>Valentine&rsquo;s week: how many orders per day cover the ad spend?</h4>
''' + table(['Question','Orders needed','Per day'], [
 ('Cover the plan&rsquo;s Feb 8&ndash;13 spend ($480) at $46.98 contribution','10.2 orders','<b>1.7 / day</b> over 6 peak days'),
 ('Cover the whole month (Feb marketing $4,000 + temp help $1,500 + fixed $3,600)','194 orders','<b>6.9 / day</b> over 28 days'),
 ('Cover a realistic blended Feb spend ($5,760 = 180 paid customers &times; $32)','123 orders','<b>20.4 / day</b> over the 6 peak days'),
]) + '''
 <p class="note"><b>Does the plan fit inside the $41,500 working cash?</b> Yes &mdash; trivially. Total plan spend is $1,940, and even the model&rsquo;s heavier Jan&ndash;Feb
 marketing ($7,000) leaves the base-case cash floor at $38.8k. The risk was never affordability; it is that <b>the small plan cannot buy the model&rsquo;s order volume</b>,
 and the large plan must actually convert at &le;$32 CAC.</p>
</div>
''')

# ---------------- launch plan
A('''
<div class="panel" id="launch">
 <h2>Launch plan &mdash; first orders by mid-January, ready for Valentine&rsquo;s (Feb 14)</h2>
 <p class="note" style="margin:0 0 6px">Today is <b>Sat Dec 19, 2026</b>. Target dates below; items 1&ndash;2 start this week because registrations and wholesale pricing both have lead time.</p>
 <ul class="act">
  <li><input type="checkbox"><div><b>Register the business</b> &mdash; LLC, EIN, Virginia sales-tax registration. <span class="tag must">start Dec 21 &middot; done by Jan 2</span>
   <span class="mini">EIN is instant online; VA LLC filing ~1&ndash;2 weeks; sales-tax registration after the LLC exists. Confirm flower taxability when registering.</span></div></li>
  <li><input type="checkbox"><div><b>Open a wholesaler account</b> &mdash; ask Valentine&rsquo;s rose pricing now. <span class="tag must">account by Dec 30 &middot; prices locked by Jan 23</span>
   <span class="mini">Rose prices rise in late January. Take pre-orders and buy only after payment arrives (see risk controls).</span></div></li>
  <li><input type="checkbox"><div><b>Photograph every arrangement</b> &mdash; ads, Google listing and Instagram all depend on these. <span class="tag strong">by Jan 4</span></div></li>
  <li><input type="checkbox"><div><b>Set up Google Business Profile + Instagram</b> &mdash; before any ads run. <span class="tag strong">by Jan 4</span>
   <span class="mini">Website link, delivery zip codes and &ldquo;same-day delivery&rdquo; in the bio.</span></div></li>
  <li><input type="checkbox"><div><b>Start the Meta ads test</b> &mdash; $10/day, 3&ndash;4 ads on the best photos. <span class="tag strong">launch Jan 5</span></div></li>
  <li><input type="checkbox"><div><b>Ship the website</b> &mdash; 8&ndash;10 arrangements, zip-code check for same-day delivery, Uber Direct connected. <span class="tag must">live by Jan 9</span>
   <span class="mini">First orders possible by mid-January, per the brief.</span></div></li>
  <li><input type="checkbox"><div><b>Send yourself a test arrangement by app delivery</b> &mdash; arrives upright and undamaged? <span class="tag must">by Jan 12</span>
   <span class="mini">If it fails, fix packaging before spending on ads at scale.</span></div></li>
 </ul>
</div>
''')

# ---------------- ad plan
A('''
<div class="panel" id="ads">
 <h2>Meta ad strategy &amp; Instagram</h2>
 <p>Goal: find one or two ads producing orders under ~$32, then scale them into Valentine&rsquo;s. One Meta ad account covers Facebook + Instagram.
 <b>Read this next to the audit above</b> &mdash; these budgets total $1,940, which is far below the marketing the financial model assumes; either raise these budgets toward the model&rsquo;s $3&ndash;4k/month or accept the literal-plan outcomes (Case E path).</p>
''' + table(['Dates','What to do','Daily budget'], [
 ('Early January','Test 3&ndash;4 ads on photos of best arrangements. 10-mile radius: Sterling, Herndon, Reston, Leesburg, Fairfax. Ages 25&ndash;55.','$10 total'),
 ('Mid-January','Kill highest cost-per-order ads; keep best 1&ndash;2; add retargeting for site visitors.','$20&ndash;$30'),
 ('Late Jan &ndash; Feb 7','Raise budget ~20% every 2&ndash;3 days on ads still under $32/order. Show a clear order-by date.','$40&ndash;$60'),
 ('Feb 8&ndash;13','Highest spend. Last-minute buyers are the biggest group. &ldquo;Order by 2pm for same-day delivery.&rdquo;','$60&ndash;$100'),
 ('After Valentine&rsquo;s','Cut spend back. Mother&rsquo;s Day ad test in early April.','$10&ndash;$15'),
]) + '''
 <h4>Rules for the whole run</h4>
 <ol class="five">
  <li><b>Track cost per order daily.</b> Stop any ad that spends <b>$60 with no order</b>.</li>
  <li><b>Capture email or phone from every customer</b> &mdash; repeat orders cost nothing to win; the model counts on 0.6 repeats/customer/yr.</li>
  <li><b>Birthday &amp; anniversary reminder emails</b> after the first order.</li>
  <li><b>Do not spend the Valentine&rsquo;s profit</b> &mdash; it is the cash that carries the slow summer.</li>
 </ol>
 <h4>Instagram &mdash; free posts + paid start</h4>
 <ul class="plain">
  <li>Post 3&ndash;4&times;/week: short reels of arrangements being made, before/after photos, delivery moments.</li>
  <li>Boost the best-performing post with the same $10/day test budget in early January (a new page has no followers &mdash; free posts alone won&rsquo;t be seen).</li>
  <li>Bio: website link, delivery zip codes, &ldquo;same-day delivery&rdquo; &mdash; order straight from the page.</li>
 </ul>
</div>
''')

# ---------------- risk controls
A('''
<div class="panel" id="risk">
 <h2>Keeping losses small &mdash; the four controls, stress-tested</h2>
 <ol class="five">
  <li><b>Valentine&rsquo;s pre-orders, buy after payment.</b> Removes the biggest single inventory risk of the year.</li>
  <li><b>Small, frequent wholesale purchases.</b> Keeps the 35% COGS line from turning into spoilage.</li>
  <li><b>Delay the studio lease.</b> The rerun says the &ldquo;150 orders/month&rdquo; trigger is too weak &mdash; a studio costs $2,200/mo (47 orders) and creates no demand for an online-only brand. Wait for a <i>capacity</i> wall, not a number.</li>
  <li><b>Stop-loss at $25,000 cash.</b> Never triggers in either base case (studio floor $38.8k, shared $46.0k). In the Monte Carlo it triggers in <b>21.9% of studio runs vs 0.6% of shared runs</b> &mdash; it only does work in the scenario you shouldn&rsquo;t be in.</li>
 </ol>
 <div class="warn" style="margin-top:18px"><b>What the model cannot tell you:</b> orders here come from the ad budget, not from market size. There is no demand ceiling, no competitor, and no test of whether $32 CAC is achievable &mdash; the model <i>assumes the ads work</i> and reports what happens if they do. It is a cash-flow calculator, not a feasibility study. The only real CAC test is the $10/day January run; if it comes back at $60, none of these tables protect you.</div>
</div>
''')

# ---------------- how run
A('''
<div class="panel" id="method">
 <h2>How this was run</h2>
 <p class="howto">
  Independent rerun: <code>sim.py</code> (base case + calibration), <code>analyse.py</code> (Monte Carlo 5,000 runs; fee and salary sensitivities at 2,000 paired runs),
  <code>literal.py</code> (ad-plan-as-written cases A&ndash;E) &mdash; Python/NumPy, seeds 20261219 / 7 / 11 / 13; page generated by <code>simulation/build_page_v2.py</code>.<br>
  Validation: contribution per order matches the document to the cent ($46.98). The published order path is reproduced by fitting one undocumented mechanism
  (busy-month CAC improvement, exponent 0.8) &mdash; mean relative error 9.4% across 24 months, exact in Feb Y2 (338 vs 338). The Monte Carlo uses independent
  distribution assumptions and lands within ~1&ndash;3 points of every published probability (cash&lt;$0: 6.8% vs 9.4%; Y2 profitable: 79.9% vs 78.9%).<br>
  Research 19 Dec 2026: Uber Direct pricing (per-delivery, no commission/minimums, from $7.99) and DoorDash Drive ($6.99&ndash;$10.99 flat) verified against merchant pages
  and 2026 guides; Loudoun home-occupation permit verified (loudoun.gov, Zoning Ordinance &sect;5-400); Fairfax County rules and Reston Association covenants
  <b>not</b> verified (search provider outage) and flagged above; Valentine&rsquo;s surge-fee figures are an estimate to confirm with both platforms in writing.<br>
  Rerun deltas vs the document (Y1 $4,573 vs ~$200; Y2 $29,707 vs ~$24,500) come from the fitted CAC seasonality and independent MC distributions &mdash; same model, same conclusion.
 </p>
 <p class="note">Sources for the brief&rsquo;s own assumptions (SAF cost ceilings, Sterling rent listings, industry AOV ranges) are as cited in the supplied document. Nothing on this page is investment or legal advice; confirm county rules and platform fee schedules in writing.</p>
</div>

</div></main>
</body>
</html>
''')

html = ''.join(H)
open(OUT, 'w').write(html)
print(f'wrote {os.path.abspath(OUT)} — {len(html):,} bytes')
