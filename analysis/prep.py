import os; os.chdir(os.path.dirname(os.path.abspath(__file__)))  # run from anywhere; paths are repo-relative
# Build segment table (difficulty epoch ∩ halving era) from per-block data. Writes data/segments.csv.
import pandas as pd, numpy as np
df = pd.read_csv('../data/hashwork_blocks.csv', usecols=['height','work_hashes','subsidy_btc','fees_btc','timestamp_s','fleet_jth_est','frontier_jth_est'])
df['era'] = df.height//210000; df['ep'] = df.height//2016
g = df.groupby(['ep','era']).agg(h0=('height','min'), h1=('height','max'), n=('height','size'), w=('work_hashes','sum'),
     sub=('subsidy_btc','sum'), fee=('fees_btc','sum'), t=('timestamp_s','median'), jf=('fleet_jth_est','mean'), jx=('frontier_jth_est','mean')).reset_index()
g['hm'] = (g.h0+g.h1)/2
g['zh'] = g.w/1e21/(g['sub']+g.fee)          # ZH per BTC earned (subsidy+fees)
g['zh_sub'] = g.w/1e21/g['sub']
g['wblk'] = g.w/g.n                          # hashes per block (≈ difficulty·2^32)
g.to_csv('../data/segments.csv', index=False)
print(len(g), g.tail(3).to_string())
