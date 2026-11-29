import os; os.chdir(os.path.dirname(os.path.abspath(__file__)))  # run from anywhere; paths are repo-relative
# Model selection for "work per bitcoin earned" vs block height.
import pandas as pd, numpy as np, json, warnings
from scipy.optimize import linprog
import statsmodels.api as sm
from statsmodels.regression.quantile_regression import QuantReg
warnings.filterwarnings('ignore')
g = pd.read_csv('../data/segments.csv')
TIP = int(g.h1.max()); S0 = 32256; S_LOW = 105000; ASIC = 218661   # first consumer ASIC (Avalon) hashing 30 Jan 2013
g = g[g.h0 >= S0].copy()
g['x'] = np.log10(g.hm); g['y'] = np.log10(g.zh)
g['rpb'] = (g['sub']+g.fee)/g.n               # BTC reward per block
g['yd'] = np.log10(g.wblk)                    # log hashes per block (difficulty)
WINDOWS = [2016, 10000, 25000, 50000, 52500, 105000, 210000]
CUTS = [315000, 420000, 525000, 630000, 735000, 840000]
sub_sched = lambda h: 50/2**np.floor(np.asarray(h)/210000)

def design(x, form, brk=None):
    x = np.asarray(x, float)
    if form == 'pl': return np.column_stack([np.ones_like(x), x])
    if form == 'quad': return np.column_stack([np.ones_like(x), x, x**2])
    if form == 'pw': return np.column_stack([np.ones_like(x), x, np.maximum(x-brk, 0)])
def ols(x, y, form='pl', w=None, brk=None):
    X = design(x, form, brk); y = np.asarray(y, float); m = sm.WLS(y, X, weights=w if w is not None else np.ones(len(y))).fit()
    return m
def best_break(x, y, w=None):
    best = None
    for k in np.linspace(np.quantile(x, .1), np.quantile(x, .9), 80):
        m = ols(x, y, 'pw', w, k)
        if best is None or m.ssr < best[1].ssr: best = (k, m)
    return best
def ic(m, n, k, extra=0):
    # Gaussian log-lik from residuals (unweighted); extra = number of extra estimated params (e.g., breakpoint)
    r = m.resid; s2 = (r**2).mean(); ll = -n/2*(np.log(2*np.pi*s2)+1); k = k+1+extra
    return dict(aic=2*k-2*ll, bic=k*np.log(n)-2*ll)
def dw(r): r = np.asarray(r); return float(((np.diff(r))**2).sum()/(r**2).sum())
def lows(df, W, start=S_LOW, end=None):
    d = df[(df.h0 >= start) & ((df.hm < end) if end else True)].copy()
    d['win'] = (d.hm//W).astype(int)
    i = d.groupby('win').y.idxmin(); L = d.loc[i, ['win','hm','x','y','zh']].copy()
    L['complete'] = (L.win+1)*W <= (end if end else TIP+1)
    return L
def envelope(x, y):
    # min sum(y - a - b x) s.t. y >= a + b x  -> maximise sum(a + b x)
    n = len(x); c = -np.array([n, x.sum()]); A = np.column_stack([np.ones(n), x]); r = linprog(c, A_ub=A, b_ub=y, bounds=[(None,None)]*2)
    return r.x
def qreg(x, y, q, form='pl'):
    return QuantReg(y, design(x, form)).fit(q=q, max_iter=5000).params

# ---------- model registry: each returns predict(h, kind) giving log10 floor (and central) ----------
def make_models(df, end=None):
    """Fit every candidate on data with hm < end. Returns dict name -> predict(h)->log10 floor."""
    d = df[df.hm < end] if end else df
    out, info = {}, {}
    w = d.n.values
    for form in ['pl', 'quad']:
        for start, tag in [(S0, 'all'), (ASIC, 'asic')]:
            dd = d[d.h0 >= start]
            m = ols(dd.x, dd.y, form, dd.n.values); q05 = np.quantile(m.resid, .05)
            out[f'OLS every-block {form} [{tag}] − q05 resid'] = (lambda p, f=form, q=q05: lambda h: design(np.log10(h), f) @ p + q)(m.params)
            info[f'OLS every-block {form} [{tag}] − q05 resid'] = m
    # piecewise
    k, m = best_break(d.x.values, d.y.values, d.n.values); q05 = np.quantile(m.resid, .05)
    out['OLS piecewise (fitted break) − q05 resid'] = (lambda p, k=k, q=q05: lambda h: design(np.log10(h), 'pw', k) @ p + q)(m.params); info['OLS piecewise (fitted break) − q05 resid'] = (k, m)
    # decomposition: log hashes/block = a + b log h ; floor = that − log10(reward/block) ; reward = subsidy schedule + recent fee/block
    for form in ['pl', 'quad']:
        for start, tag in [(S0, 'all'), (ASIC, 'asic')]:
            dd = d[d.h0 >= start]; m = ols(dd.x, dd.yd, form, dd.n.values)
            r_fit = dd.yd - (design(dd.x, form) @ m.params); q05 = np.quantile(r_fit, .05)
            fee = (dd.fee.tail(52).sum()/dd.n.tail(52).sum())     # last ~2 years of fees per block
            nm = f'Difficulty {form} [{tag}] ÷ subsidy schedule − q05'
            out[nm] = (lambda p, f=form, q=q05, fee=fee: lambda h: design(np.log10(h), f) @ p + q - np.log10(sub_sched(h)+fee) - 21)(m.params); info[nm] = m
    # recent-window variants (last 420k blocks of the training data): tests whether slope decay should be modelled by using recent data
    last = (end if end else TIP) - 420000
    dd = d[d.h0 >= last]
    m = ols(dd.x, dd.yd, 'pl', dd.n.values); q05 = np.quantile(dd.yd - design(dd.x, 'pl') @ m.params, .05); fee = dd.fee.tail(52).sum()/dd.n.tail(52).sum()
    out['Difficulty pl [last 420k] ÷ subsidy schedule − q05'] = (lambda p, q=q05, fee=fee: lambda h: design(np.log10(h), 'pl') @ p + q - np.log10(sub_sched(h)+fee) - 21)(m.params); info['Difficulty pl [last 420k] ÷ subsidy schedule − q05'] = m
    p = qreg(dd.x.values, dd.yd.values, 0.05, 'pl')
    out['Difficulty q5% [last 420k] ÷ subsidy schedule'] = (lambda p, fee=fee: lambda h: design(np.log10(h), 'pl') @ p - np.log10(sub_sched(h)+fee) - 21)(p); info['Difficulty q5% [last 420k] ÷ subsidy schedule'] = p
    m = ols(dd.x, dd.y, 'pl', dd.n.values); q05 = np.quantile(m.resid, .05)
    out['OLS every-block pl [last 420k] − q05 resid'] = (lambda p, q=q05: lambda h: design(np.log10(h), 'pl') @ p + q)(m.params); info['OLS every-block pl [last 420k] − q05 resid'] = m
    da = d[d.h0 >= ASIC]; p = qreg(da.x.values, da.yd.values, 0.05, 'pl'); fee = da.fee.tail(52).sum()/da.n.tail(52).sum()
    out['Difficulty q5% [asic] ÷ subsidy schedule'] = (lambda p, fee=fee: lambda h: design(np.log10(h), 'pl') @ p - np.log10(sub_sched(h)+fee) - 21)(p); info['Difficulty q5% [asic] ÷ subsidy schedule'] = p
    # quantile regressions on segments (start S_LOW, like the lows)
    dq = d[d.h0 >= S_LOW]
    for q in [0.01, 0.05]:
        for form in ['pl', 'quad']:
            p = qreg(dq.x.values, dq.y.values, q, form); nm = f'Quantile {int(q*100)}% {form} [105k+]'
            out[nm] = (lambda p, f=form: lambda h: design(np.log10(h), f) @ p)(p); info[nm] = p
        p = qreg(dq[dq.h0 >= ASIC].x.values, dq[dq.h0 >= ASIC].y.values, q, 'pl'); nm = f'Quantile {int(q*100)}% pl [asic]'
        out[nm] = (lambda p: lambda h: design(np.log10(h), 'pl') @ p)(p); info[nm] = p
    p = envelope(dq.x.values, dq.y.values); out['Lower envelope pl [105k+]'] = (lambda p: lambda h: design(np.log10(h), 'pl') @ p)(p); info['Lower envelope pl [105k+]'] = p
    # lows-per-window
    for W in WINDOWS:
        L = lows(d, W, end=end)
        if end is not None: L = L[L.complete]           # only completed windows are known at time `end`
        if len(L) < 4: continue
        for form in ['pl', 'quad']:
            if form == 'quad' and len(L) < 6: continue
            m = ols(L.x, L.y, form); nm = f'Lows {W:,} {form}'
            out[nm] = (lambda p, f=form: lambda h: design(np.log10(h), f) @ p)(m.params); info[nm] = (m, L)
        LA = L[L.hm >= ASIC]
        if len(LA) >= 4:
            m = ols(LA.x, LA.y, 'pl'); nm = f'Lows {W:,} pl [asic]'
            out[nm] = (lambda p: lambda h: design(np.log10(h), 'pl') @ p)(m.params); info[nm] = (m, LA)
    return out, info

# ---------- 1. in-sample diagnostics ----------
full, INFO = make_models(g)
ins = []
for nm, obj in INFO.items():
    row = dict(model=nm)
    if nm.startswith('Lows'):
        m, L = obj; n = len(L); k = len(m.params); row.update(n=n, slope=float(m.params[1]), r2=float(m.rsquared), sd=float(np.sqrt((m.resid**2).mean())), dw=dw(m.resid), **ic(m, n, k))
        if 'quad' in nm: row['curv'] = float(m.params[2])
    elif nm.startswith('OLS piecewise'):
        k_, m = obj; dd = g; row.update(n=len(dd), slope=float(m.params[1]), slope2=float(m.params[1]+m.params[2]), brk=float(10**k_), r2=float(m.rsquared), sd=float(np.sqrt((m.resid**2).mean())), dw=dw(m.resid), **ic(m, len(dd), 3, 1))
    elif (nm.startswith('OLS') or nm.startswith('Difficulty')) and not isinstance(obj, np.ndarray):
        m = obj; n = int(m.nobs); row.update(n=n, slope=float(m.params[1]), r2=float(m.rsquared), sd=float(np.sqrt((m.resid**2).mean())), dw=dw(m.resid), **ic(m, n, len(m.params)))
        if 'quad' in nm: row['curv'] = float(m.params[2])
    else:
        p = obj; row.update(slope=float(p[1]))
        if len(p) == 3: row['curv'] = float(p[2])
    ins.append(row)
ins = pd.DataFrame(ins)

# floor quality in-sample: fraction of blocks (since 105k) below the floor, and median gap to data
d105 = g[g.h0 >= S_LOW]
def floor_stats(f, d):
    gap = d.y.values - f(d.hm.values); wts = d.n.values
    return dict(breach_pct=float(100*wts[gap < 0].sum()/wts.sum()), med_gap_dex=float(np.median(gap)), worst_breach_dex=float(gap.min()))
fs = pd.DataFrame([dict(model=nm, **floor_stats(f, d105)) for nm, f in full.items()])
ins = ins.merge(fs, on='model', how='outer')

# ---------- 2. walk-forward ----------
wf = []
for X in CUTS:
    mods, _ = make_models(g, end=X)
    for H in [105000, 210000]:
        hz = g[(g.hm >= X) & (g.hm < X+H)]
        if len(hz) == 0: continue
        for nm, f in mods.items():
            pred = f(hz.hm.values); gap = hz.y.values - pred
            wf.append(dict(model=nm, cut=X, H=H, low_err=float(gap.min()), end_gap=float(gap[-1]),
                           breach_pct=float(100*hz.n.values[gap < 0].sum()/hz.n.sum()), med_gap=float(np.median(gap))))
wf = pd.DataFrame(wf)
summ = wf.groupby(['model','H']).agg(n_cuts=('cut','size'), mean_low_err=('low_err','mean'), mae_low=('low_err', lambda v: np.abs(v).mean()),
        worst_low_err=('low_err','min'), mean_end_gap=('end_gap','mean'), mean_breach=('breach_pct','mean'), max_breach=('breach_pct','max'), med_gap=('med_gap','mean')).reset_index()
# ---------- 3. slope stability ----------
stab = []
for st in [32256, 105000, 210000, ASIC, 315000, 420000, 525000, 630000, 735000]:
    dd = g[g.h0 >= st]; m = ols(dd.x, dd.y, 'pl', dd.n.values); md = ols(dd.x, dd.yd, 'pl', dd.n.values)
    row = dict(start=st, every_block_slope=float(m.params[1]), difficulty_slope=float(md.params[1]))
    for W in [50000, 105000]:
        L = lows(g, W, start=max(st, S_LOW)); L = L[L.hm >= st]
        if len(L) >= 3: row[f'lows_{W}_slope'] = float(ols(L.x, L.y).params[1]); row[f'lows_{W}_n'] = len(L)
    stab.append(row)
stab = pd.DataFrame(stab)
# local slope per halving era (every-block and difficulty)
loc = []
for e in range(0, 5):
    dd = g[(g.h0 >= max(e*210000, S0)) & (g.h1 < (e+1)*210000)]
    if len(dd) > 5: loc.append(dict(era=e, h_from=int(dd.h0.min()), h_to=int(dd.h1.max()), work_slope=float(ols(dd.x, dd.y, 'pl', dd.n.values).params[1]), difficulty_slope=float(ols(dd.x, dd.yd, 'pl', dd.n.values).params[1])))
loc = pd.DataFrame(loc)
# ---------- 4. window sensitivity (full sample, PL, start 105k) ----------
ws = []
for W in WINDOWS:
    L = lows(g, W); m = ols(L.x, L.y); LA = L[L.hm >= ASIC]; ma = ols(LA.x, LA.y)
    mq = ols(L.x, L.y, 'quad') if len(L) >= 6 else None
    ws.append(dict(window=W, n=len(L), slope=float(m.params[1]), r2=float(m.rsquared), resid_sd=float(np.sqrt((m.resid**2).mean())), dw=dw(m.resid),
                   asic_n=len(LA), asic_slope=float(ma.params[1]), asic_r2=float(ma.rsquared), quad_curv=float(mq.params[2]) if mq is not None else None,
                   quad_bic_gain=float(ic(m, len(L), 2)['bic']-ic(mq, len(L), 3)['bic']) if mq is not None else None))
ws = pd.DataFrame(ws)
# ---------- 5. projections ----------
H_PROJ = [1050000, 1260000, 1470000, 2028636]
proj = pd.DataFrame([dict(model=nm, **{f'{h}': float(10**f(np.array([h]))[0]) for h in H_PROJ}) for nm, f in full.items()])
today = dict(block=TIP, zh_now=float(g.zh.iloc[-1]))
for nm, f in full.items(): pass
pd.set_option('display.width', 250); pd.set_option('display.max_rows', 200); pd.set_option('display.max_columns', 30)
print('=== window sensitivity ==='); print(ws.round(3).to_string())
print('=== slope stability ==='); print(stab.round(2).to_string())
print('=== local slope by era ==='); print(loc.round(2).to_string())
print('=== in-sample ==='); print(ins.round(3).to_string())
print('=== walk-forward H=105k ==='); print(summ[summ.H == 105000].sort_values('mae_low').round(3).to_string())
print('=== walk-forward H=210k ==='); print(summ[summ.H == 210000].sort_values('mae_low').round(3).to_string())
print('=== projections (ZH/BTC) ==='); print(proj.to_string(float_format=lambda v: f'{v:,.0f}'))
json.dump(dict(window_sensitivity=ws.to_dict('records'), slope_stability=stab.to_dict('records'), local_slope=loc.to_dict('records'),
               in_sample=ins.to_dict('records'), walk_forward_summary=summ.to_dict('records'), walk_forward_detail=wf.to_dict('records'),
               projections=proj.to_dict('records'), today=today), open('../results/fit_comparison.json', 'w'), indent=1, default=float)
