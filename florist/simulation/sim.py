"""
Florist Monte Carlo engine. Vectorized over runs, looped over 731 days
(Jan 1 2027 .. Dec 31 2028); site launches Jan 10 2027. numpy only.

EVERY input is an ASSUMPTION, not measured data.
T(lo,mode,hi)=triangular, L(median,sigma)=lognormal, per the brief.
Choices the brief left open are tagged [ASSUMPTION].
"""
import numpy as np
from datetime import date, timedelta

DAYS = 731
START = date(2027, 1, 1)
DATES = [START + timedelta(days=i) for i in range(DAYS)]
MONTH = np.array([d.month for d in DATES])
YEAR = np.array([d.year for d in DATES])
DOM = np.array([d.day for d in DATES])
DOW = np.array([d.weekday() for d in DATES])       # Mon=0
LAUNCH = (date(2027, 1, 10) - START).days          # idx 9
START_CASH = 40000.0
LIFEMAX = 14

SEASON = np.array([0.85, 1.0, 0.95, 1.0, 1.05, 0.9, 0.8, 0.8, 0.9, 1.0, 1.0, 1.1])
SEASON_DAY = SEASON[MONTH - 1].astype(np.float32)


def ix(d):
    return (d - START).days


VAL = [ix(date(2027, 2, 14)), ix(date(2028, 2, 14))]
MOT = [ix(date(2027, 5, 9)), ix(date(2028, 5, 14))]
V_WIN, M_WIN = 14, 9

v_before = np.full(DAYS, -1, np.int16)
m_before = np.full(DAYS, -1, np.int16)
for t in VAL:
    for d in range(V_WIN + 1):
        if 0 <= t - d < DAYS:
            v_before[t - d] = d
for t in MOT:
    for d in range(M_WIN + 1):
        if 0 <= t - d < DAYS:
            m_before[t - d] = d

v_ramp = np.where(v_before >= 0, np.exp(-0.35 * np.maximum(v_before, 0)), 0.0).astype(np.float32)
m_ramp = np.where(m_before >= 0, np.exp(-0.40 * np.maximum(m_before, 0)), 0.0).astype(np.float32)

peak = np.zeros(DAYS, bool)                        # the 3 peak delivery days
for t in VAL + MOT:
    peak[t - 2:t + 1] = True

hol_t = np.full(DAYS, -1, np.int32)                # holiday targeted by an order placed on day t
for t in VAL:
    sl = slice(max(0, t - V_WIN), t + 1)
    hol_t[sl] = t
for t in MOT:
    sl = slice(max(0, t - M_WIN), t + 1)
    hol_t[sl] = np.where(hol_t[sl] < 0, t, hol_t[sl])
    # if both windows overlap, the nearer holiday wins (Valentine's already set)

# ---- ad schedule ($/day) ----------------------------------------------------
def ad_schedule(mult=1.0):
    a = np.zeros(DAYS)
    a[LAUNCH:] = 15.0
    a[ix(date(2027, 1, 28)):ix(date(2027, 2, 8)) + 1] = 60
    a[ix(date(2027, 2, 9)):ix(date(2027, 2, 13)) + 1] = 120
    a[ix(date(2027, 2, 14))] = 60
    a[ix(date(2028, 1, 27)):ix(date(2028, 2, 7)) + 1] = 60
    a[ix(date(2028, 2, 8)):ix(date(2028, 2, 12)) + 1] = 120
    a[ix(date(2028, 2, 13))] = 60
    for t in MOT:
        a[t - 13:t] = 40
    a[ix(date(2027, 11, 15)):ix(date(2027, 12, 18)) + 1] = 25
    a[ix(date(2028, 11, 15)):ix(date(2028, 12, 18)) + 1] = 25
    a[:LAUNCH] = 0.0
    return (a * mult).astype(np.float32)


# ---- buying calendar --------------------------------------------------------
buy_days = np.zeros(DAYS, bool)
for t in range(max(0, LAUNCH - 6), DAYS):
    if DOW[t] in (1, 4):                            # Tuesday, Friday
        buy_days[t] = True
for t in VAL:
    for o in (9, 6, 4, 3, 2, 1):
        if 0 <= t - o < DAYS:
            buy_days[t - o] = True
for t in MOT:
    for o in (6, 4, 2, 1):
        if 0 <= t - o < DAYS:
            buy_days[t - o] = True
next_buy = np.full(DAYS, -1, np.int32)
_nb = -1
for t in range(DAYS - 1, -1, -1):
    next_buy[t] = _nb
    if buy_days[t]:
        _nb = t


def draw(rng, R):
    p = {}
    L = lambda med, s: (med * np.exp(rng.normal(0, s, R))).astype(np.float32)
    T = lambda lo, mo, hi: rng.triangular(lo, mo, hi, R).astype(np.float32)
    p['market'] = L(1.0, 0.35)
    p['cpc'] = L(40.0, 0.54)
    p['up_v'] = L(2.5, 0.30)
    p['up_m'] = L(1.5, 0.25)
    p['click_v'] = L(1.4, 0.25)
    p['ov1'] = L(8.0, 0.45)
    p['om1'] = L(4.0, 0.40)
    y2 = L(1.0, 0.15)
    p['ov2'] = (p['ov1'] * y2).astype(np.float32)
    p['om2'] = (p['om1'] * y2).astype(np.float32)
    p['org0'] = L(0.30, 0.60)
    p['g'] = L(0.08, 0.70)
    p['repu'] = L(0.30, 0.50)
    p['aov'] = L(62.0, 0.12)
    p['fshare'] = T(0.26, 0.31, 0.38)
    p['ws_v'] = T(1.2, 1.5, 2.0)
    p['ws_m'] = T(1.1, 1.25, 1.5)
    p['loss'] = T(0.03, 0.07, 0.12)
    p['remake'] = T(0.01, 0.03, 0.06)
    p['shelf'] = T(4.5, 6.0, 8.0)
    p['cooler'] = T(30.0, 50.0, 90.0)
    p['wsmin'] = T(75.0, 125.0, 200.0)
    p['emN'] = T(0.60, 0.80, 0.95)
    p['emP'] = T(0.15, 0.35, 0.60)
    p['far'] = T(0.25, 0.40, 0.60)
    p['fail'] = T(0.02, 0.035, 0.07)
    p['hwage'] = T(16.0, 19.0, 23.0)
    p['pack'] = T(2.5, 4.0, 6.0)
    p['fx'] = (T(40, 60, 120) + T(110, 160, 260) + T(35, 60, 100) +
               T(60, 100, 200) + T(40, 60, 90) + T(75, 150, 300)).astype(np.float32)
    p['start'] = (T(600, 1000, 1800) + T(3000, 5000, 8500) + T(200, 400, 900) +
                  T(1500, 2500, 4000) + T(300, 900, 2500) + T(400, 800, 1500) +
                  T(500, 1000, 2500)).astype(np.float32)
    p['rent'] = (T(900, 1250, 1800) + T(60, 100, 160)).astype(np.float32)
    # [ASSUMPTION] hired-driver economics for the policy grid
    p['drv_w'] = np.full(R, 24.0, np.float32)       # $/h, 8h shift, 3h minimum
    p['drv_pay'] = np.full(R, 1.12, np.float32)     # payroll burden
    p['drv_cap'] = np.full(R, 18.0, np.float32)     # deliveries per driver per day
    return p


def run(seed=20270110, R=1000, s=0.5, fee=8.0, delivery='courier', ad_mult=1.0,
        stress=None, keep_daily=False, params=None):
    st = dict(stress or {})
    rng = np.random.default_rng(seed)
    p = draw(rng, R) if params is None else params
    name = st.get('name', 'baseline')

    demand_mult = float(st.get('demand_mult', 1.0))
    paid_mult = float(st.get('paid_mult', 1.0))
    hol_scale = float(st.get('hol_scale', 1.0))
    cpc_mult = float(st.get('cpc_mult', 1.0))
    if st.get('wage_plus') or st.get('fx_mult') or st.get('repu_mult') or st.get('over'):
        p = dict(p)
        if st.get('wage_plus'):
            p['hwage'] = (p['hwage'] + float(st['wage_plus'])).astype(np.float32)
        if st.get('fx_mult'):          # [knob] fixed-cost level
            p['fx'] = (p['fx'] * float(st['fx_mult'])).astype(np.float32)
        if st.get('repu_mult'):         # [knob] repeat purchase rate
            p['repu'] = (p['repu'] * float(st['repu_mult'])).astype(np.float32)
        if st.get('pack_mult'):
            p['pack'] = (p['pack'] * float(st['pack_mult'])).astype(np.float32)
        if st.get('org_mult'):          # [knob] organic acquisition engine
            p['org0'] = (p['org0'] * float(st['org_mult'])).astype(np.float32)
            p['g'] = (p['g'] * float(st['g_mult'])).astype(np.float32) if st.get('g_mult') else p['g']
        for k, v in (st.get('over') or {}).items():
            p[k] = np.full(R, float(v), np.float32)
    # captured AFTER overlays so stress/knob overrides actually take effect
    mkt = p['market']
    shelf = np.maximum(1.0, p['shelf'] - float(st.get('shelf_minus', 0.0)))
    be_per_order = ((1.0 + p['loss']) * (1.0 + p['remake'])).astype(np.float32)

    ads = ad_schedule(ad_mult)
    win_mult = np.ones(DAYS, np.float32)
    cpc_win = np.ones(DAYS, np.float32) * cpc_mult
    if st.get('ad_cost_weeks'):
        cpc_win[:LAUNCH + 7 * int(st['ad_cost_weeks'])] *= 2.5
    if st.get('summer_mult'):
        win_mult[np.isin(MONTH, [6, 7, 8])] *= float(st['summer_mult'])
    for (t0, t1, f) in st.get('day_mult', []):
        win_mult[t0:t1 + 1] *= f

    # deterministic paid orders/day: spend / effective cost per customer
    cpc_eff = p['cpc'][:, None] * (np.maximum(ads[None, :], 1e-6) / 20.0) ** 0.15 \
        / mkt[:, None] ** 0.7 * cpc_win[None, :]
    click = 1.0 + (p['click_v'][:, None] - 1.0) * (v_ramp[None, :] + 0.5 * m_ramp[None, :])
    uplift = (1.0 + (p['up_v'][:, None] - 1.0) * v_ramp[None, :]) * \
             (1.0 + (p['up_m'][:, None] - 1.0) * m_ramp[None, :])
    cpc_eff = cpc_eff * click / uplift
    paid = np.where(ads[None, :] > 0, ads[None, :] * paid_mult / np.maximum(cpc_eff, 1e-9), 0.0)\
        .astype(np.float32)

    months = np.maximum((np.arange(DAYS) - LAUNCH) / 30.44, 0.0)
    growth = np.minimum(1.0 + p['g'][:, None] * months[None, :], 6.0)
    yr27 = (YEAR == 2027)[None, :]
    peak_ov = np.where(yr27, p['ov1'][:, None], p['ov2'][:, None]).astype(np.float32)
    peak_om = np.where(yr27, p['om1'][:, None], p['om2'][:, None]).astype(np.float32)
    hol_mult = np.maximum(1.0 + hol_scale * (peak_ov - 1.0) * v_ramp[None, :],
                          1.0 + hol_scale * (peak_om - 1.0) * m_ramp[None, :])
    if st.get('mothers_mult') is not None:
        is_m = (m_before[None, :] >= 0) & (m_ramp[None, :] > v_ramp[None, :])
        hol_mult = np.where(is_m, 1.0 + (hol_mult - 1.0) * float(st['mothers_mult']), hol_mult)
    organic = (p['org0'][:, None] * growth * SEASON_DAY[None, :] * hol_mult *
               mkt[:, None] ** 0.7).astype(np.float32)          # [ASSUMPTION] market factor

    fee_el = float(max(1.0 - 0.012 * fee * float(st.get('fee_elastic', 1.0)), 0.2))
    base = fee_el * demand_mult

    price = (p['aov'][:, None] * (1.0 + 0.12 * (v_before >= 0)[None, :] +
             0.05 * (m_before >= 0)[None, :]) * float(st.get('price_mult', 1.0))).astype(np.float32)
    gross = price + np.float32(fee)

    noise = np.ones(DAYS, np.float32)
    z = rng.standard_normal(DAYS) * 0.08
    x = 0.0
    for t in range(DAYS):
        x = 0.7 * x + z[t] * np.sqrt(1 - 0.49)
        noise[t] = np.exp(x)
    unit = (p['fshare'][:, None] * p['aov'][:, None]).astype(np.float32) * noise[None, :]
    vday = (v_before >= 0) & (v_before <= 10)
    mday = (m_before >= 0) & (m_before <= 7)
    rose = float(st.get('rose_mult', 1.0))
    unit[:, vday] *= p['ws_v'][:, None] * rose
    unit[:, mday] *= p['ws_m'][:, None]

    cap = np.where(peak, 70, 24)
    for (t0, t1, c) in st.get('cap_override', []):
        cap[t0:t1 + 1] = c

    cash = np.full(R, START_CASH)
    min_cash = cash.copy()
    rep = np.full(R, 0.97)
    customers = np.zeros(R)
    stock = np.zeros((R, LIFEMAX), np.float32)
    inv_cost = np.full(R, float(np.mean(unit)), np.float64)
    sched = np.zeros((R, DAYS), np.int32)
    pend_be = np.zeros(R)
    pend_c = np.zeros(R)

    K = ('arr', 'acc', 'turn', 'deliv', 'lost', 'used', 'rev', 'ads', 'paidn', 'orgn', 'repn',
         'buy_be', 'buy_d', 'em_be', 'em_d', 'cou_d', 'hel_d', 'pack_d', 'ref_d', 'card_d',
         'fx_d', 'start_d', 'waste_be', 'salv_d', 'kill_be', 'cb_be', 'cb_d', 'refail', 'redel')
    A = {k: np.zeros(R) for k in K}
    cash_daily = np.zeros((R, DAYS), np.float32) if keep_daily else None
    ord_daily = np.zeros((R, DAYS), np.int32) if keep_daily else None
    m6 = m12 = c6 = c12 = y2s = np.zeros(R)
    V_A, V_B = ix(date(2027, 2, 1)), ix(date(2027, 2, 14))
    v_cash0 = np.zeros(R)
    alpha = 0.05                                    # [ASSUMPTION] ~20-day reputation memory

    for t in range(DAYS):
        # --- morning: yesterday's purchase arrives ---
        if pend_be.any() and pend_be.sum() > 0:
            hold = stock.sum(1)
            put = np.minimum(pend_be, np.maximum(p['cooler'] - hold, 0.0))
            uc_arr = pend_c / np.maximum(pend_be, 1e-9)
            tot = hold + put
            inv_cost = np.where(tot > 0, (hold * inv_cost + put * uc_arr) / np.maximum(tot, 1e-9),
                                inv_cost)
            stock[:, 0] += put.astype(np.float32)
            spill = pend_be - put
            if spill.any():
                sc = spill * uc_arr
                A['waste_be'] += spill
                A['salv_d'] += sc * 0.3
                cash += sc * 0.3
            pend_be[:] = 0.0
            pend_c[:] = 0.0

        rep_mult = np.clip((rep / 0.97) ** 4.0, 0.3, 1.1)
        if t < LAUNCH:
            lam = np.zeros(R, np.float32)
            lam_rep = np.zeros(R, np.float32)
        else:
            lam = (paid[:, t] + organic[:, t]) * base * win_mult[t] * rep_mult
            lam_rep = customers * p['repu'] / 365.0 * SEASON_DAY[t] * hol_mult[:, t] \
                * base * win_mult[t] * rep_mult
            lam = lam + lam_rep
        arr = np.round(rng.poisson(lam) * rng.gamma(6.0, 1 / 6.0, R)).astype(np.int64)
        if st.get('viral') and st['viral'][0] <= t <= st['viral'][1]:
            arr = arr + int(st['viral'][2])
        A['arr'] += arr

        n_paid = rng.binomial(arr, np.clip(np.where(lam > 0, paid[:, t] * base * win_mult[t]
                                * rep_mult / np.maximum(lam, 1e-9), 0), 0, 1))
        lam_rep_share = np.where(lam > 0, lam_rep / np.maximum(lam, 1e-9), 0)
        n_rep = rng.binomial(arr - n_paid, np.clip(lam_rep_share, 0, 1))
        n_org = arr - n_paid - n_rep
        A['paidn'] += n_paid
        A['orgn'] += n_org
        A['repn'] += n_rep
        customers += n_paid + n_org                 # repeat buyers are not new customers

        # --- assign delivery dates ---
        left = arr.astype(np.int64)
        if 0 <= hol_t[t] < DAYS:
            h = int(hol_t[t])
            cats = [min(max(t, h - 2), DAYS - 1), min(max(t, h - 1), DAYS - 1),
                    min(h, DAYS - 1), min(h + 1, DAYS - 1), min(h + 2, DAYS - 1),
                    min(h + 3, DAYS - 1)]
            probs = (0.232, 0.300, 0.368, 0.04, 0.03, 0.03)
        else:
            cats = [min(t + k, DAYS - 1) for k in range(6)]
            probs = (0.22, 0.28, 0.20, 0.12, 0.10, 0.08)
        for c, pr in zip(cats, probs):
            take = rng.binomial(np.maximum(left, 0), pr)
            left -= take
            room = np.maximum(cap[c] - sched[:, c], 0)
            ok = np.minimum(room, take)
            sched[:, c] += ok
            A['turn'] += take - ok
        A['turn'] += np.maximum(left, 0)

        orders = sched[:, t].astype(np.int64)
        A['acc'] += orders

        # --- production ---
        need = orders * be_per_order
        usable = np.where(np.arange(LIFEMAX)[None, :] < shelf[:, None], stock, 0.0)
        cum = np.cumsum(usable, 1)
        take_c = np.clip(usable - np.maximum(cum - need[:, None], 0.0), 0, None)
        drawn = take_c.sum(1)
        stock -= take_c.astype(np.float32)
        A['used'] += drawn
        short = np.maximum(need - drawn, 0.0)
        em_be = short * np.where(peak[t], p['emP'], p['emN'])
        em_c = em_be * unit[:, t] * 1.7
        lost = np.minimum(np.floor((short - em_be) / be_per_order), orders).astype(np.int64)
        fulfill = (orders - lost).astype(np.int64)
        A['lost'] += lost
        A['em_be'] += em_be
        A['em_d'] += em_c
        cash -= em_c
        A['used'] += em_be                          # emergency flowers go straight to benches

        # --- delivery ---
        base_c = (9.75 + 3.75 * p['far']) * float(st.get('deliv_mult', 1.0)) \
            * float(st.get('fuel_mult', 1.0))
        surge = np.where(peak[t], rng.uniform(1.0, 1.5, R), 1.0)
        if delivery == 'courier':
            cc = fulfill * base_c * surge
            cash -= cc
            A['cou_d'] += cc
            p_fail = np.clip(p['fail'] * (2.2 if peak[t] else 1.0), 0, 0.95)
        else:
            nd = np.ceil(fulfill / p['drv_cap'])
            cc = np.where(fulfill > 0, nd * 8.0 * p['drv_w'] * p['drv_pay'], 0.0)
            cash -= cc
            A['cou_d'] += cc
            p_fail = np.clip(p['fail'] * 0.7 * (1.5 if peak[t] else 1.0), 0, 0.9)
        if st.get('force_fail') and st['force_fail'][0] <= t <= st['force_fail'][1]:
            p_fail = np.full(R, float(st['force_fail'][2]), np.float32)
        if st.get('noshow') and st['noshow'][0] <= t <= st['noshow'][1]:
            p_fail = np.clip(p_fail + float(st['noshow'][2]), 0, 0.95)
        fails = rng.binomial(np.maximum(fulfill, 0), p_fail)
        rfail = rng.binomial(fails, 0.55)
        redel = fails - rfail
        if delivery == 'courier':
            rc = redel * base_c
            cash -= rc
            A['cou_d'] += rc
        A['refail'] += rfail
        A['redel'] += redel

        cb = rng.binomial(np.maximum(fulfill - fails, 0).astype(np.int64),
                          float(st.get('chargeback', 0.0)))
        cb_amt = cb * (gross[:, t] + 15.0)          # [ASSUMPTION] $15 chargeback fee
        A['cb_be'] += cb
        A['cb_d'] += cb_amt
        cash -= cb_amt
        delivered = np.maximum(fulfill - fails - cb, 0)
        A['deliv'] += delivered

        nh = np.ceil(np.maximum(orders - 24, 0) / 20.0)
        hc = nh * 8.0 * p['hwage'] * 1.12
        cash -= hc
        A['hel_d'] += hc

        # --- cash for orders placed today ---
        o = orders.astype(np.float64)
        rev = o * gross[:, t]
        cash += rev
        A['rev'] += rev
        card = o * (0.029 * gross[:, t] + 0.30)
        cash -= card
        A['card_d'] += card
        pk = o * p['pack']
        cash -= pk
        A['pack_d'] += pk
        ref = (rfail + lost) * gross[:, t]
        cash -= ref
        A['ref_d'] += ref
        ac = float(ads[t])
        cash -= ac
        A['ads'] += ac
        if t == 0:
            cash -= p['start']
            A['start_d'] += p['start']
        if t > LAUNCH and DOM[t] == 1:
            fx = p['fx'] + (p['rent'] if st.get('rented') else 0.0)
            cash -= fx
            A['fx_d'] += fx

        ok_rate = np.where(orders > 0, delivered / np.maximum(orders, 1), 1.0)
        rep = rep + alpha * (np.clip(ok_rate, 0, 1) - rep)
        if st.get('rep_set') is not None and t == int(st['rep_set'][0]):
            rep = np.minimum(rep, float(st['rep_set'][1]))

        # --- end of day: age, expiry, cooler failure ---
        aged = np.zeros_like(stock)
        aged[:, 1:] = stock[:, :-1]
        expired = np.arange(LIFEMAX)[None, :] >= (shelf[:, None] + 1)  # [ASSUMPTION] 1-day transport loss
        waste = np.where(expired, aged, 0.0).sum(1)
        stock = np.where(expired, 0.0, aged).astype(np.float32)
        wc = waste * inv_cost
        A['waste_be'] += waste
        sal = 0.30 * wc
        cash += sal
        A['salv_d'] += sal
        kill = rng.random(R) < 0.15 / 365.0
        if st.get('cooler_kill') and st['cooler_kill'][0] <= t <= st['cooler_kill'][1]:
            kill = np.ones(R, bool)
        if kill.any():
            d = stock[kill].sum(1) * 0.6
            stock[kill] *= 0.4
            A['kill_be'][kill] += d

        # --- buying ---
        if buy_days[t] and t < DAYS - 1:
            hold = stock.sum(1)
            free = np.maximum(p['cooler'] - hold, 0.0)
            nb = int(next_buy[t]) if next_buy[t] > t else DAYS - 1
            d0, d1 = t + 1, min(nb, DAYS - 1)
            nspan = max(d1 - d0 + 1, 1)
            confirmed = sched[:, d0:d1 + 1].sum(1).astype(np.float64)
            fc_base = (paid[:, d0:d1 + 1] + organic[:, d0:d1 + 1]) * win_mult[d0:d1 + 1][None, :]
            fc = fc_base.sum(1) * base * rep_mult
            fc_rep = customers * p['repu'] / 365.0 * (SEASON_DAY[d0:d1 + 1][None, :] *
                                                      hol_mult[:, d0:d1 + 1]).sum(1) * base
            fc = (fc + fc_rep) * nspan / nspan
            sig = 0.5 if peak[d0:d1 + 1].any() else 0.25
            fc = fc * np.exp(rng.normal(0, sig, R) - 0.5 * sig * sig)
            qty = np.clip((confirmed + s * fc) * 1.03 - hold, 0.0, free)
            uc = unit[:, t]
            spend = qty * uc
            bump = (spend > 0) & (spend < p['wsmin'])
            extra = np.where(bump, np.minimum((p['wsmin'] - spend) / np.maximum(uc, 1e-6),
                                              np.maximum(free - qty, 0.0)), 0.0)
            qty = qty + extra
            spend = qty * uc
            cash -= spend
            A['buy_be'] += qty
            A['buy_d'] += spend
            pend_be += qty
            pend_c += spend

        cash = np.where(np.isfinite(cash), cash, -1e12)
        min_cash = np.minimum(min_cash, cash)
        if keep_daily:
            cash_daily[:, t] = cash
            ord_daily[:, t] = orders
        if t == ix(date(2027, 6, 30)):
            m6, c6 = cash.copy(), A['deliv'].copy()
        if t == ix(date(2027, 12, 31)):
            m12, c12 = cash.copy(), A['deliv'].copy()
        if t == ix(date(2028, 1, 1)):
            y2s = cash.copy()
        if t == V_A - 1:
            v_cash0 = cash.copy()

    deliv_n = np.maximum(A['deliv'], 1.0)
    flowers_net = A['buy_d'] + A['em_d'] - A['salv_d']
    outflows = (A['ads'] + flowers_net + A['cou_d'] + A['hel_d'] + A['pack_d'] + A['ref_d'] +
                A['card_d'] + A['fx_d'] + A['start_d'] + A['cb_d'])
    profit = A['rev'] - outflows
    hours = 0.4 * A['deliv'] + 80 * 24.0

    # ---- conservation checks ----
    leftover = stock.sum(1)
    chk_stems = float(np.max(np.abs(A['buy_be'] + A['em_be'] -
                          (A['used'] + A['waste_be'] + A['kill_be'] + leftover))))
    chk_orders = float(np.max(np.abs(A['arr'] - (A['acc'] + A['turn']))))
    flow = (A['rev'] + A['salv_d'] - A['ads'] - A['buy_d'] - A['em_d'] - A['cou_d'] -
            A['hel_d'] - A['pack_d'] - A['ref_d'] - A['card_d'] - A['fx_d'] - A['start_d'] -
            A['cb_d'])
    chk_cash = float(np.max(np.abs((cash - START_CASH) - flow)))

    return dict(
        name=name, R=R, s=s, fee=fee, delivery=delivery, ad_mult=ad_mult,
        result=cash - START_CASH, final_cash=cash, min_cash=min_cash, profit=profit,
        p_lose=float(np.mean(cash - START_CASH < 0)),
        p_broke=float(np.mean(min_cash < 0)),
        p_below10k=float(np.mean(min_cash < 10000)),
        peak_cash=np.maximum(0.0, START_CASH - min_cash),
        cash_m6=m6, cash_m12=m12, y2_op=cash - y2s,
        arr=A['arr'], acc=A['acc'], turn=A['turn'], deliv=A['deliv'], lost=A['lost'],
        refunds=(A['refail'] + A['lost'] + A['cb_be']),
        rev=A['rev'], ads=A['ads'], paidn=A['paidn'], orgn=A['orgn'], repn=A['repn'],
        buy_be=A['buy_be'], em_be=A['em_be'], em_d=A['em_d'], buy_d=A['buy_d'],
        cou=A['cou_d'], hel=A['hel_d'], pack=A['pack_d'], refd=A['ref_d'], card=A['card_d'],
        fx=A['fx_d'], start=A['start_d'], cb=A['cb_d'], waste_be=A['waste_be'],
        kill_be=A['kill_be'], salv=A['salv_d'], flowers_net=flowers_net,
        customers=customers, rep=rep, hours=hours,
        waste_pct=A['waste_be'] / np.maximum(A['buy_be'] + A['em_be'], 1e-9),
        flower_pct=flowers_net / np.maximum(A['rev'], 1e-9),
        deliv_per=A['cou_d'] / deliv_n,
        cac=A['ads'] / np.maximum(A['paidn'], 1),
        pph=profit / hours,
        val27_cash=(cash_daily[:, V_B] - v_cash0).astype(np.float64) if keep_daily else None,
        val27_orders=(ord_daily[:, max(0, V_A - 5):V_B + 1].sum(1).astype(np.float64)
                      if keep_daily else None),
        chk_stems=chk_stems, chk_orders=chk_orders, chk_cash=chk_cash,
        daily=cash_daily, ord_daily=ord_daily,
    )
