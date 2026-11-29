import os; os.chdir(os.path.dirname(os.path.abspath(__file__)))  # run from anywhere; paths are repo-relative
"""Ratchet floor back-test and drawdown table used in the post.

Ratchet floor at difficulty period c: min work per block over the prior LOOKBACK blocks, held flat,
divided by (scheduled subsidy + average fee per block over that lookback). Back-tested from every
ASIC-era period (h >= 218,000) over the next 105k and 210k blocks. Writes results/ratchet_results.json.
"""
import json, numpy as np, pandas as pd
S = pd.read_csv('../data/segments.csv'); S = S[S.h0 >= 32256].reset_index(drop=True)
d = S.wblk.values; h0 = S.h0.values; hm = S.hm.values; n = S.n.values; fee_blk = S.fee.values/n; zh = S.zh.values
sub = lambda hh: 50/2**np.floor(np.asarray(hh, float)/210000)
def base(c, tw):
    p = (h0 < c) & (h0 >= c-tw); return d[p].min(), np.average(fee_blk[p], weights=n[p])
out = dict(backtest=[], margin_history=None)
for tw in [52500, 105000]:
    for H in [105000, 210000]:
        rows = []
        for c in h0[h0 >= 218000]:
            if c + H > h0[-1] + 2016: continue
            b, f = base(c, tw); m = (h0 >= c) & (h0 < c+H)
            gap = np.log10(zh[m]) - np.log10(b/(sub(hm[m])+f)/1e21)
            rows.append(dict(c=int(c), breach_pct=float((gap < 0).mean()*100), min_gap_dex=float(gap.min())))
        r = pd.DataFrame(rows)
        out['backtest'].append(dict(lookback=tw, horizon=H, starts=len(r), starts_with_breach=int((r.breach_pct > 0).sum()),
                                    mean_breach_pct=float(r.breach_pct.mean()), worst_min_gap_dex=float(r.min_gap_dex.min()),
                                    worst_at=int(r.c[r.min_gap_dex.idxmin()]), median_min_gap_dex=float(r.min_gap_dex.median())))
mg = []
for i, c in enumerate(h0):
    if c < 218000: continue
    b, f = base(c, 105000); mg.append(dict(c=int(c), margin_dex=float(np.log10(zh[i]/(b/(sub(hm[i])+f)/1e21)))))
mg = pd.DataFrame(mg); out['margin_history'] = dict(min=float(mg.margin_dex.min()), median=float(mg.margin_dex.median()), today=float(mg.margin_dex.iloc[-1]),
                                                     lowest_5=mg.nsmallest(5, 'margin_dex').to_dict('records'))
TIP = int(S.h1.max()) + 1; b, f = base(TIP, 105000)
out['today'] = dict(zh_per_btc=float(zh[-1]), ratchet_floor_zh=float(b/(sub(TIP)+f)/1e21),
                    projections={str(hh): float(b/(sub(hh)+f)/1e21) for hh in [1050000, 1260000, 1470000, 2028636]})
# never-lower-later check and drawdowns
out['min_ratio_difficulty_105k_later'] = float(min(d[h0 >= h0[i]+105000][0]/d[i] for i in range(len(h0)) if h0[i] >= 218000 and h0[i]+105000 <= h0[-1]))
P = pd.DataFrame(json.load(open('../data/btc_price_blockchaininfo.json'))['values']); P = P[P.y > 0]; P['date'] = pd.to_datetime(P.x, unit='s')
S['date'] = pd.to_datetime(S.t, unit='s'); dd = []
for a, z in [('2011-01', '2011-12'), ('2013-06', '2015-06'), ('2017-06', '2019-03'), ('2021-01', '2023-01'), ('2024-06', '2026-12')]:
    p = P[(P.date >= a) & (P.date <= z)].y.values; q = S[(S.date >= a) & (S.date <= z)].wblk.values
    dd.append(dict(window=f'{a}..{z}', price_drawdown=float((p/np.maximum.accumulate(p)-1).min()), difficulty_drawdown=float((q/np.maximum.accumulate(q)-1).min())))
out['drawdowns'] = dd
json.dump(out, open('../results/ratchet_results.json', 'w'), indent=1)
print(json.dumps({k: v for k, v in out.items() if k != 'margin_history'}, indent=1)); print('margin', out['margin_history']['today'], out['margin_history']['min'])
