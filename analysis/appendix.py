import os; os.chdir(os.path.dirname(os.path.abspath(__file__)))  # run from anywhere; paths are repo-relative
import json, numpy as np, pandas as pd, datetime as dt
S = pd.read_csv('../data/segments.csv')
S = S[S.h0 >= 32256].copy()                       # same exclusion as main analysis
S['date'] = pd.to_datetime(S.t, unit='s')
S['zh_btc'] = S.zh                                 # work per BTC earned, ZH (subsidy+fees)
TH_PER_ZH = 1e9
def elec(jth, p): return jth*TH_PER_ZH/3.6e6*p     # $/ZH
S['elec_lo'] = elec(S.jf, 0.03); S['elec_mid'] = elec(S.jf, 0.05); S['elec_hi'] = elec(S.jf, 0.07)

# ---- capex anchors: (date, $/TH, label, kind) ----
CAP = [
 ('2009-06-01', 1e6/0.04, 'CPU (Core 2 Quad, ~0.02-0.06 MH/s per $)', 'Bitcoin Wiki non-specialized hardware'),
 ('2010-09-01', 1e6/2.0,  'GPU (Radeon HD 5870, ~1.65-2.34 MH/s per $)', 'Bitcoin Wiki non-specialized hardware'),
 ('2011-12-01', 1e6/1.0,  'GPU HD 6990 (~0.9-1.1) / FPGA Icarus, ModMiner, X6500 (~0.66-0.75 MH/s per $)', 'Bitcoin Wiki'),
 ('2013-02-01', 1299/66.3e-3, 'Avalon Batch 1, 66.3 GH/s, $1,299', 'Bitcoin Wiki mining hardware comparison'),
 ('2014-12-01', 370/1.155, 'Antminer S5, 1.155 TH/s, $370', 'Bitcoin Wiki mining hardware comparison'),
 ('2015-09-01', 1823/4.86, 'Antminer S7, 4.86 TH/s, $1,823', 'Bitcoin Wiki mining hardware comparison'),
 ('2016-06-01', 2100/14.0, 'Antminer S9 launch, 14 TH/s, $2,100', 'CriptoNoticias 1 Jun 2016'),
 ('2018-12-01', 200/13.5, 'S9 secondhand < $200 (resale)', 'MinerUpdate'),
 ('2019-04-01', 2366/53, 'Antminer S17 Pro launch, 53 TH/s, $2,366', 'ForkLog Apr 2019'),
 ('2020-03-23', 2920/110, 'S19 Pro launch, 110 TH/s, ~$2,920', 'Cointelegraph 23 Mar 2020'),
 ('2020-11-15', 28, 'Luxor rig index, top tier $28/TH', 'The Block 17 Dec 2020'),
 ('2020-12-17', 35, 'Luxor rig index $35/TH', 'The Block 17 Dec 2020'),
 ('2021-05-07', 119.25, 'Hashrate Index <38 J/TH peak', 'Cointelegraph (Hashrate Index)'),
 ('2022-12-25', 15.71, 'Hashrate Index <38 J/TH', 'Cointelegraph (Hashrate Index)'),
 ('2023-10-01', 17.0, 'S21 launch $14-19.6/TH', 'Hashrate Index blog'),
 ('2026-01-01', 30.0, 'S23 Hyd listed ~$30/TH', 'Bull Miners (citing Bitmain)'),
 ('2026-03-16', 21.15, 'Hashrate Index <14 J/TH band launch', 'Bull Miners (citing Hashrate Index)'),
 ('2026-09-01', 18.38, 'Hashrate Index <14 J/TH', 'Bull Miners (citing Hashrate Index)'),
]
cd = pd.to_datetime([c[0] for c in CAP]); cy = np.log10([c[1] for c in CAP])
cx = cd.values.astype('datetime64[s]').astype(float)
price_th = lambda ts: 10**np.interp(ts, cx, cy)
# fleet capex basis: $/TH of the machines running at t, weighted by when hashrate was bought
# purchases at segment s = growth (max(dH,0)) + replacement of the fleet over its life (H*dt/L)
Hs = S.wblk.values; ts_ = S.t.values; dtv = np.r_[np.diff(ts_), np.diff(ts_)[-1]]
ps = price_th(ts_)
def capex_series(L):
    Ls = L*3.156e7; buy = np.maximum(np.r_[0, np.diff(Hs)], 0) + Hs*dtv/Ls
    out = []
    for i, t in enumerate(ts_):
        m = (ts_ > t-Ls) & (ts_ <= t)
        out.append(np.sum(buy[m]*ps[m])/np.sum(buy[m]))
    return np.array(out)/(L*3.156e7*1e12/1e21)
S['cap_lo'] = capex_series(3); S['cap_hi'] = capex_series(2); S['cap_mid'] = capex_series(2.5)

# ---- filings: cost per BTC (USD) ----
F = [  # (period start, end, $/BTC, series, source)
 ('2021-01-01','2021-12-31', 11939, 'Riot cost to mine ex-depreciation (2021 method)', 'Riot FY2022 release'),
 ('2022-01-01','2022-12-31',  8461, 'Riot cost to mine ex-miner depreciation', 'Riot FY2024 release'),
 ('2023-01-01','2023-12-31',  3831, 'Riot cost to mine ex-miner depreciation', 'Riot FY2024 release'),
 ('2024-01-01','2024-12-31', 32216, 'Riot cost to mine ex-miner depreciation', 'Riot FY2024 release'),
 ('2022-01-01','2022-12-31', 24561, 'Riot incl. miner depreciation', 'Riot FY2024 release'),
 ('2023-01-01','2023-12-31', 36521, 'Riot incl. miner depreciation', 'Riot FY2024 release'),
 ('2024-01-01','2024-12-31', 64421, 'Riot incl. miner depreciation', 'Riot FY2024 release'),
 ('2023-07-01','2023-09-30', 25000, 'CoinShares listed-miner cash cost', 'CoinShares 2024 Mining Report'),
 ('2024-01-01','2024-03-31', 47200, 'CoinShares listed-miner cash cost', 'CoinShares (via LinkedIn summary, Nov 2024)'),
 ('2024-04-01','2024-06-30', 49500, 'CoinShares listed-miner cash cost', 'CoinShares Q3 2024 report'),
 ('2024-07-01','2024-09-30', 55950, 'CoinShares listed-miner cash cost', 'CoinShares Q3 2024 report'),
 ('2025-04-01','2025-06-30', 74600, 'CoinShares listed-miner cash cost', 'CoinShares Q4 2025 report'),
 ('2025-10-01','2025-12-31', 79995, 'CoinShares listed-miner cash cost', 'CoinShares Q1 2026 report'),
 ('2024-04-01','2024-06-30', 96100, 'CoinShares listed-miner all-in', 'CoinShares (via LinkedIn summary, Nov 2024)'),
 ('2024-07-01','2024-09-30',106000, 'CoinShares listed-miner all-in', 'CoinShares Q3 2024 report'),
 ('2025-04-01','2025-06-30',137800, 'CoinShares listed-miner all-in', 'CoinShares Q4 2025 report'),
]
rows=[]
for a,b,usd,ser,src in F:
    m=(S.date>=a)&(S.date<=b); zh=S.w[m].sum()/(S['sub'][m]+S.fee[m]).sum()/1e21; hm=np.average(S.hm[m], weights=S.n[m])
    tm=np.average(S.t[m]); i=(S.t-tm).abs().idxmin()
    rows.append(dict(start=a,end=b,usd_per_btc=usd,series=ser,source=src,zh_per_btc=zh,height=hm,usd_per_zh=usd/zh,
                     model_elec_mid=S.elec_mid[i], model_cap_mid=S.cap_mid[i]))
FD=pd.DataFrame(rows); FD.to_csv('../results/appendix_filings.csv',index=False)
allin=FD[FD.series.str.contains('all-in')]
k_other = float(np.median(allin.usd_per_zh/(allin.model_elec_mid+allin.model_cap_mid)))
# upper edge = (elec_hi + cap_hi) * k_other ; lower edge = elec_lo
S['allin_hi'] = (S.elec_hi+S.cap_hi)*k_other
S['allin_mid'] = (S.elec_mid+S.cap_mid)*k_other
S['modeled_only'] = S.date < '2021-01-01'

# ---- price ----
P = pd.DataFrame(json.load(open('../data/btc_price_blockchaininfo.json'))['values']); P=P[P.y>0]
P['h'] = np.interp(P.x, S.t, (S.h0+S.h1)/2)
def lin(x,y):
    X=np.c_[np.ones(len(x)),x]; b=np.linalg.lstsq(X,y,rcond=None)[0]; return b
W=105000; out=[]
for a in range(105000, int(S.h1.max())+1, W):
    pm=(P.h>=a)&(P.h<a+W); sm=(S.h0>=a)&(S.h0<a+W)
    if pm.sum()<30 or sm.sum()<5: continue
    pl=P[pm].loc[P[pm].y.idxmin()]; j=(S.t-pl.x).abs().idxmin(); wl=S[sm].loc[S[sm].zh_btc.idxmin()]
    out.append(dict(win=a, price_low=pl.y, price_low_h=pl.h, price_low_date=str(pd.to_datetime(pl.x,unit='s').date()),
        work_low_zh=wl.zh_btc, work_low_h=wl.hm,
        zh_at_price_low=S.zh_btc[j], elec_lo_at=S.elec_lo[j], allin_mid_at=S.allin_mid[j], allin_hi_at=S.allin_hi[j],
        usd_zh_mid_at=S.allin_mid[j]))
L=pd.DataFrame(out)
L['implied_elec_lo_btc']=L.zh_at_price_low*L.elec_lo_at
L['implied_allin_mid_btc']=L.zh_at_price_low*L.allin_mid_at
L['implied_allin_hi_btc']=L.zh_at_price_low*L.allin_hi_at
L['price_over_allin_mid']=L.price_low/L.implied_allin_mid_btc
L['price_over_elec_lo']=L.price_low/L.implied_elec_lo_btc
bw=lin(np.log10(L.work_low_h),np.log10(L.work_low_zh)); bp=lin(np.log10(L.price_low_h),np.log10(L.price_low))
# $/ZH slope at the price lows and over all segments in the same range
bz=lin(np.log10(L.price_low_h),np.log10(L.usd_zh_mid_at))
bwp=lin(np.log10(L.price_low_h),np.log10(L.zh_at_price_low))
mS=S.h0>=105000
bze=lin(np.log10(S.hm[mS]),np.log10(S.elec_mid[mS])); bza=lin(np.log10(S.hm[mS]),np.log10(S.allin_mid[mS]))
bzc=lin(np.log10(S.hm[mS]),np.log10(S.cap_mid[mS]))
gap=bw[1]-bp[1]
R=dict(k_other=k_other, slope_work_lows=bw[1], slope_price_lows=bp[1], gap=gap,
       slope_work_at_price_lows=bwp[1], slope_usd_zh_at_price_lows=bz[1],
       slope_usd_zh_elec_all=bze[1], slope_usd_zh_allin_all=bza[1], slope_usd_zh_capex_all=bzc[1],
       share_gap_explained_allin=-bza[1]/gap, share_gap_explained_elec=-bze[1]/gap,
       share_gap_explained_at_lows=-bz[1]/(bwp[1]-bp[1]),
       implied_slope_allin=bw[1]+bza[1],
       today=dict(date=str(S.date.iloc[-1].date()), zh_btc=S.zh_btc.iloc[-1], jth=S.jf.iloc[-1],
           elec_lo=S.elec_lo.iloc[-1], elec_hi=S.elec_hi.iloc[-1], cap_lo=S.cap_lo.iloc[-1], cap_hi=S.cap_hi.iloc[-1],
           allin_mid=S.allin_mid.iloc[-1], allin_hi=S.allin_hi.iloc[-1],
           btc_elec_lo=S.zh_btc.iloc[-1]*S.elec_lo.iloc[-1], btc_elec_hi=S.zh_btc.iloc[-1]*S.elec_hi.iloc[-1],
           btc_allin_mid=S.zh_btc.iloc[-1]*S.allin_mid.iloc[-1], btc_allin_hi=S.zh_btc.iloc[-1]*S.allin_hi.iloc[-1],
           price=float(P.y.iloc[-1]), price_date=str(pd.to_datetime(P.x.iloc[-1],unit='s').date())),
       first=dict(date=str(S.date.iloc[0].date()), elec_mid=S.elec_mid.iloc[0], allin_mid=S.allin_mid.iloc[0]))
json.dump(dict(summary=R, lows=L.to_dict('records'), filings=FD.to_dict('records'),
               capex_anchors=[dict(date=c[0],usd_per_th=c[1],label=c[2],source=c[3]) for c in CAP]),
          open('../results/appendix_results.json','w'), indent=1, default=float)
S[['ep','h0','h1','date','zh_btc','jf','elec_lo','elec_mid','elec_hi','cap_lo','cap_mid','cap_hi','allin_mid','allin_hi','modeled_only']].to_csv('../results/appendix_dollars_per_zh.csv',index=False)
pd.set_option('display.width',250)
print(json.dumps(R,indent=1,default=float))
print(L[['win','price_low_date','price_low','zh_at_price_low','implied_elec_lo_btc','implied_allin_mid_btc','implied_allin_hi_btc','price_over_allin_mid']].to_string(float_format=lambda v:f'{v:.4g}'))
print(FD[['start','series','usd_per_btc','zh_per_btc','usd_per_zh','model_elec_mid','model_cap_mid']].to_string(float_format=lambda v:f'{v:.4g}'))
