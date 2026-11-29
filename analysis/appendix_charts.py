import os; os.chdir(os.path.dirname(os.path.abspath(__file__)))  # run from anywhere; paths are repo-relative
import json, numpy as np, pandas as pd, matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter, FixedLocator
S=pd.read_csv('../results/appendix_dollars_per_zh.csv',parse_dates=['date']); R=json.load(open('../results/appendix_results.json'))
FD=pd.DataFrame(R['filings']); L=pd.DataFrame(R['lows'])
P=pd.DataFrame(json.load(open('../data/btc_price_blockchaininfo.json'))['values']); P=P[P.y>0]
seg=pd.read_csv('../data/segments.csv'); P['h']=np.interp(P.x, seg.t, (seg.h0+seg.h1)/2)
S['hm']=(S.h0+S.h1)/2
BG='#fbfaf7'; plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11})
def usd(v,_=None):
    if v>=1e9: return f'${v/1e9:g}B'
    if v>=1e6: return f'${v/1e6:g}M'
    if v>=1e3: return f'${v/1e3:g}k'
    if v>=1: return f'${v:g}'
    return f'${v:g}'
def years(ax):
    t=ax.secondary_xaxis('top'); yrs=[2010,2011,2012,2013,2014,2016,2018,2020,2022,2024,2026]
    hs=[float(np.interp(pd.Timestamp(f'{y}-01-01').timestamp(), seg.t, (seg.h0+seg.h1)/2)) for y in yrs]
    t.xaxis.set_major_locator(FixedLocator(hs)); t.set_xticklabels([str(y) for y in yrs],fontsize=9.5,color='#555')
    t.xaxis.set_minor_locator(FixedLocator([]))
def hx(ax):
    ax.set_xscale('log'); ticks=[50e3,100e3,200e3,300e3,500e3,700e3,1e6]
    ax.xaxis.set_major_locator(FixedLocator(ticks)); ax.xaxis.set_minor_locator(FixedLocator([]))
    ax.set_xticklabels(['50k','100k','200k','300k','500k','700k','1M']); ax.set_xlabel('Block height (log scale)')
# ---------- chart 1: $/ZH ----------
fig,ax=plt.subplots(figsize=(13,7.6)); fig.patch.set_facecolor(BG); ax.set_facecolor(BG)
x=S.hm
ax.fill_between(x,S.elec_lo,S.allin_hi,color='#c9d6e8',alpha=.45,lw=0,label='Band: electricity-only (3¢/kWh) to modeled all-in (7¢, 2-yr life, ×overhead)')
ax.fill_between(x,S.elec_lo,S.elec_hi,color='#f0a030',alpha=.55,lw=0,label='Electricity: fleet J/TH × 3–7¢ per kWh')
ax.fill_between(x,S.cap_lo,S.cap_hi,facecolor='none',edgecolor='#2f6db5',hatch='////',lw=0,alpha=.7,label='Hardware: $/TH amortized over 2–3 years')
ax.plot(x,S.cap_lo,color='#2f6db5',lw=.9); ax.plot(x,S.cap_hi,color='#2f6db5',lw=.9)
m=S.date>='2021-01-01'
ax.plot(x,S.allin_mid,color='#1d3557',lw=1.2,ls=(0,(4,3)),alpha=.8)
ax.plot(x[m],S.allin_mid[m],color='#1d3557',lw=2.2,label='Modeled all-in, central (calibrated to filings 2024–25)')
mk=dict(ms=8,ls='none')
for ser,st,lab in [('CoinShares listed-miner all-in',dict(marker='D',color='#c1121f'),'CoinShares listed miners: all-in'),
                   ('CoinShares listed-miner cash cost',dict(marker='o',mfc='none',color='#c1121f',mew=1.6),'CoinShares listed miners: cash cost'),
                   ('Riot incl. miner depreciation',dict(marker='s',color='#2a9d8f'),'Riot: incl. miner depreciation'),
                   ('Riot cost to mine ex-miner depreciation',dict(marker='s',mfc='none',color='#2a9d8f',mew=1.6),'Riot: ex-depreciation, net of power credits')]:
    d=FD[FD.series==ser]; ax.plot(d.height,d.usd_per_zh,label=lab,**mk,**st)
d=FD[FD.series.str.contains('2021 method')]; ax.plot(d.height,d.usd_per_zh,marker='s',mfc='none',color='#2a9d8f',mew=1.6,ms=8,ls='none')
ax.set_yscale('log'); hx(ax); years(ax); ax.set_xlim(32256,1.0e6); ax.set_ylim(30,2e9)
ax.yaxis.set_major_formatter(FuncFormatter(usd)); ax.set_ylabel('US dollars per zettahash (log scale)')
ax.grid(True,which='major',color='#ddd',lw=.7)
for h,lab in [(45e3,'CPU'),(75e3,'GPU'),(160e3,'GPU + FPGA'),(260e3,'ASIC')]:
    ax.text(h,1.1e9,lab,ha='center',fontsize=10,color='#555',fontweight='bold')
ax.axvspan(32256,690000,ymin=0,ymax=1,color='none')
ax.text(330e3,45,'Before 2021: modeled only (no public-miner filings);\nhardware prices from launch lists and a few resale points',fontsize=9.5,color='#555',ha='center')
t=R['summary']['today']
ax.annotate(f"Today: electricity ~${t['elec_lo']:.0f}–{t['elec_hi']:.0f}/ZH\nmodeled all-in ~${t['allin_mid']:.0f}/ZH (central)",
            xy=(978000,t['allin_mid']),xytext=(120e3,250),fontsize=10,arrowprops=dict(arrowstyle='->',color='#333'))
ax.legend(loc='upper right',fontsize=9.3,frameon=True,facecolor='white',framealpha=.92,bbox_to_anchor=(1,0.93))
fig.suptitle('What a zettahash costs in dollars',x=0.07,ha='left',fontsize=20,fontweight='bold',y=.985)
fig.text(0.07,0.925,'Estimated US$ cost to produce 10²¹ hashes, by difficulty period. Appendix layer: the floor fit itself uses no dollars.',fontsize=11,color='#444')
fig.text(0.07,0.015,'Sources: Bitcoin Wiki hardware tables; Bitmain launch prices; Hashrate Index ASIC Price Index (via press); CoinShares mining reports; Riot annual results.\nFleet J/TH: spec sheets pre-2018, CBECI after '
         '(CBECI is partly price-informed). All ESTIMATES.',fontsize=8.3,color='#666',wrap=True)
plt.subplots_adjust(left=.08,right=.98,top=.855,bottom=.12)
fig.savefig('../proposal/appendix_dollars_per_zh.png',dpi=160,facecolor=BG); plt.close()
# ---------- chart 2: implied cost per BTC vs price ----------
fig,ax=plt.subplots(figsize=(13,7.2)); fig.patch.set_facecolor(BG); ax.set_facecolor(BG)
c_lo=S.zh_btc*S.elec_lo; c_hi=S.zh_btc*S.allin_hi; c_mid=S.zh_btc*S.allin_mid
ax.fill_between(x,c_lo,c_hi,color='#c9d6e8',alpha=.6,lw=0,label='Implied cost per BTC: electricity-only (3¢) to modeled all-in (upper)')
ax.plot(x,c_lo,color='#e08a00',lw=1.6,label='Electricity-only lower edge (work per BTC × fleet J/TH × 3¢/kWh)')
ax.plot(x,c_mid,color='#1d3557',lw=1.8,label='Modeled all-in, central')
ax.plot(P.h,P.y,color='#888',lw=.8,alpha=.8,label='Bitcoin price (daily average, blockchain.info)')
ax.plot(L.price_low_h,L.price_low,'o',color='black',ms=8,mfc='white',mew=1.8,label='Lowest price in each 105,000-block half epoch')
ax.set_yscale('log'); hx(ax); years(ax); ax.set_xlim(60e3,1.0e6); ax.set_ylim(1e-3,5e5)
ax.yaxis.set_major_formatter(FuncFormatter(usd)); ax.set_ylabel('US dollars per bitcoin (log scale)')
ax.grid(True,which='major',color='#ddd',lw=.7); ax.legend(loc='lower right',fontsize=9.5,facecolor='white',framealpha=.92)
fig.suptitle('Work × dollars per zettahash vs. the price lows',x=0.07,ha='left',fontsize=20,fontweight='bold',y=.985)
fig.text(0.07,0.925,'Since 2015 every half-epoch price low sat between the electricity-only edge and the modeled all-in cost.',fontsize=11,color='#444')
fig.text(0.07,0.015,'Implied cost = work per BTC earned (from block headers) × estimated $/ZH. Dollar inputs are ESTIMATES; hardware prices and CBECI efficiency partly track price (circularity).',fontsize=8.3,color='#666')
plt.subplots_adjust(left=.08,right=.98,top=.86,bottom=.1)
fig.savefig('../proposal/appendix_cost_vs_price.png',dpi=160,facecolor=BG); plt.close()
