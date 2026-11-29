import os; os.chdir(os.path.dirname(os.path.abspath(__file__)))  # run from anywhere; paths are repo-relative
# Recommended model: work per BTC = difficulty floor (market) / reward per block (protocol).
import pandas as pd, numpy as np, json, statsmodels.api as sm
g = pd.read_csv('../data/segments.csv'); g = g[g.h0 >= 32256].copy()
g['x'] = np.log10(g.hm); g['yd'] = np.log10(g.wblk); g['y'] = np.log10(g.zh)
TIP = int(g.h1.max()); H46 = 2028636; Y0 = 2026 + 333/365; BPY = 52560
sub = lambda h: 50/2**np.floor(np.asarray(h, float)/210000)
X = lambda x, f: np.column_stack([np.ones_like(x), x] + ([x**2] if f == 'quad' else []))
fee_now = float(g.fee.tail(26).sum()/g.n.tail(26).sum())
def fit(d, f):
    m = sm.WLS(d.yd.values, X(d.x.values, f), weights=d.n.values).fit(); r = d.yd.values - X(d.x.values, f) @ m.params
    return m.params, float(np.quantile(r, .05)), m
P, Q, M = fit(g, 'quad')
slope_now = P[1] + 2*P[2]*np.log10(TIP); turn = 10**(-P[1]/(2*P[2]))
dl = g[g.h0 >= TIP-420000]; PL, QL, ML = fit(dl, 'pl')
# HAC SE of recent slope
mh = sm.OLS(dl.yd.values, X(dl.x.values, 'pl')).fit(cov_type='HAC', cov_kwds={'maxlags': 26})
def floor_zh(h, which='quad', fee=fee_now):
    h = np.atleast_1d(np.asarray(h, float)); lx = np.log10(h)
    ld = (X(lx, 'quad') @ P + Q) if which == 'quad' else (X(lx, 'pl') @ PL + QL)
    return 10**(ld - 21)/(sub(h)+fee)
cur_wblk = float(g.wblk.iloc[-1])
def flat(h, fee=fee_now): return cur_wblk/1e21/(sub(h)+fee)
out = dict(fee_now=fee_now, quad_params=P.tolist(), quad_q05=Q, difficulty_slope_now_quad=float(slope_now), turning_point_block=float(turn),
           recent_params=PL.tolist(), recent_q05=QL, recent_slope=float(PL[1]), recent_slope_hac_se=float(mh.bse[1]),
           floor_now_quad=float(floor_zh(TIP)[0]), floor_now_recent=float(floor_zh(TIP, "pl")[0]), zh_now=float(g.zh.iloc[-1]),
           breach_pct_quad=float(100*g.n[(g.yd - (X(g.x.values, 'quad') @ P + Q)) < 0].sum()/g.n.sum()))
rows = []
for h in [1050000, 1260000, 1470000, 1680000, 1890000, H46]:
    for fee_s, fee in [('flat 0.02', fee_now), ('0.25 BTC', 0.25)]:
        rows.append(dict(block=h, year=round(Y0+(h-TIP)/BPY, 1), fees=fee_s, subsidy=float(sub(h)), flat_difficulty=float(flat(h, fee)),
                         recent_slope=float(floor_zh(h, "pl", fee)[0]), decaying_slope=float(floor_zh(h, "quad", fee)[0]),
                         hashrate_x_recent=float(10**(X(np.log10([h]), 'pl') @ PL + QL)[0]/cur_wblk), hashrate_x_quad=float(10**(X(np.log10([h]), 'quad') @ P + Q)[0]/cur_wblk)))
out['projections'] = rows
json.dump(out, open('../results/model_results.json', 'w'), indent=1, default=float)
print(json.dumps({k: v for k, v in out.items() if k != 'projections'}, indent=1, default=float))
print(pd.DataFrame(rows).to_string(float_format=lambda v: f'{v:,.3g}'))
