import os; os.chdir(os.path.dirname(os.path.abspath(__file__)))  # run from anywhere; paths are repo-relative
# Walk-forward test of difficulty-floor forms (market part only). Metric: min(y - floor) over horizon, in dex.
import pandas as pd, numpy as np, statsmodels.api as sm, json
g = pd.read_csv('../data/segments.csv'); g = g[g.h0 >= 32256].copy(); g['x'] = np.log10(g.hm); g['yd'] = np.log10(g.wblk)
def feat(d, kind):
    x = d.x.values; h = d.hm.values
    return {'pl': np.column_stack([np.ones_like(x), x]), 'quad': np.column_stack([np.ones_like(x), x, x**2]), 'exp': np.column_stack([np.ones_like(x), h/1e6])}[kind]
MODELS = {f'{k} [{lab}]': (k, w) for k in ['pl', 'quad', 'exp'] for lab, w in [('all', None), ('since 420k', 420000), ('last 420k', -420000), ('last 210k', -210000)]}
rows = []
for X in [525000, 630000, 735000, 840000]:
    for H in [105000, 210000]:
        hz = g[(g.hm >= X) & (g.hm < X+H)]
        for nm, (k, w) in MODELS.items():
            st = 32256 if w is None else (w if w > 0 else X + w)
            d = g[(g.h0 >= st) & (g.hm < X)]
            if len(d) < 10: continue
            m = sm.WLS(d.yd.values, feat(d, k), weights=d.n.values).fit(); q = np.quantile(d.yd.values - feat(d, k) @ m.params, .05)
            gap = hz.yd.values - (feat(hz, k) @ m.params + q)
            rows.append(dict(model=nm, cut=X, H=H, min_gap=gap.min(), breach=100*hz.n.values[gap < 0].sum()/hz.n.sum()))
r = pd.DataFrame(rows)
s = r.groupby(['model', 'H']).agg(mae=('min_gap', lambda v: np.abs(v).mean()), bias=('min_gap', 'mean'), worst=('min_gap', 'min'), breach=('breach', 'mean')).reset_index()
pd.set_option('display.width', 200)
for H in [105000, 210000]: print(H); print(s[s.H == H].sort_values('mae').round(3).to_string(index=False))
print(r.pivot_table(index='model', columns=['H', 'cut'], values='min_gap').round(2).to_string())
json.dump(dict(summary=s.to_dict('records'), detail=r.to_dict('records')), open('../results/difficulty_walkforward.json', 'w'), indent=1, default=float)
