import os; os.chdir(os.path.dirname(os.path.abspath(__file__)))  # run from anywhere; paths are repo-relative
"""Rebuild data/hashwork_blocks.csv (one row per block, ~140 MB, not committed) from data/blocks.jsonl.

Work per block is exact: 2^256 / (target + 1), decoded from the compact `bits` field
(Bitcoin Core's chainwork increment, ~ difficulty x 2^32). Subsidy = 50 / 2^floor(h/210000).
Fees are the block's totalFees (sats) from mempool.space. The J/TH columns are ESTIMATES
(spec-sheet frontier, 2x frontier before 2018, CBECI fleet averages after) used only by the energy/dollar layers.
"""
import json, csv, numpy as np
B = {}
for l in open('../data/blocks.jsonl'):
    try: rec = json.loads(l)
    except Exception: continue
    for b in rec['blocks']: B[b['height']] = b
H = np.array(sorted(B)); TIP = int(H.max())
assert len(H) == TIP + 1, f'missing blocks: have {len(H)}, tip {TIP}; re-run fetch_headers.py'
def target(bits): e = bits >> 24; m = bits & 0xffffff; return m * (1 << (8*(e-3)))
A = json.load(open('../data/anchors.json'))
fh = np.array([x[3] for x in A['frontier']]); fe = np.log10([x[1] for x in A['frontier']])
ch = np.array([v[1] for v in A['camb'].values()]); ce = np.log10([v[0] for v in A['camb'].values()])
front = lambda h: 10**np.interp(h, fh, fe)
def fleet(h):
    h = np.asarray(h, float); out = np.where(h < ch[0], 2*front(h), 10**np.interp(h, ch, ce))
    return np.where(h > ch[-1], front(h)*(10**ce[-1]/front(ch[-1])), out)
fl = fleet(H.astype(float)); fr = front(H.astype(float))
with open('../data/hashwork_blocks.csv', 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['height','bits','difficulty','work_hashes','subsidy_btc','fees_btc','timestamp_s','median_time_past_s','fleet_jth_est','frontier_jth_est'])
    for i, h in enumerate(H):
        b = B[h]; W = 2**256/(target(b['bits'])+1)
        w.writerow([h, b['bits'], b['difficulty'], f'{W:.6e}', 50/2**(h//210000), (b['fees'] or 0)/1e8, int(b['timestamp']), int(b['mediantime']), f'{fl[i]:.4g}', f'{fr[i]:.4g}'])
print('wrote', len(H), 'blocks to data/hashwork_blocks.csv, tip', TIP)
