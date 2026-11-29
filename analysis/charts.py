import os; os.chdir(os.path.dirname(os.path.abspath(__file__)))  # run from anywhere; paths are repo-relative
import pandas as pd, numpy as np, json, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.ticker import FixedLocator, FuncFormatter, NullLocator
import statsmodels.api as sm
g = pd.read_csv('../data/segments.csv'); g = g[g.h0 >= 32256].copy(); g['x'] = np.log10(g.hm); g['yd'] = np.log10(g.wblk); g['y'] = np.log10(g.zh)
MR = json.load(open('../results/model_results.json')); FC = json.load(open('../results/fit_comparison.json'))
TIP = int(g.h1.max()); H46 = 2028636; FEE = MR['fee_now']; PL = np.array(MR['recent_params']); QL = MR['recent_q05']
sub = lambda h: 50/2**np.floor(np.asarray(h, float)/210000)
floor = lambda h: 10**(PL[0] + PL[1]*np.log10(h) + QL - 21)/(sub(h)+FEE)
cur_wblk = float(g.wblk.iloc[-1]); flat = lambda h: cur_wblk/1e21/(sub(h)+FEE)
g['fb'] = g.fee/g.n
def ratchet_base(c, tw=105000):
    p = (g.h0 < c) & (g.h0 >= c-tw); return float(g.wblk[p].min()), float(np.average(g.fb[p], weights=g.n[p]))
RB, RF = ratchet_base(TIP+1)
ratchet = lambda h: RB/1e21/(sub(h)+RF)
# backtest: floor set at the start of each 105k half epoch from the prior 105k blocks
BT = []
for c in range(525000, TIP, 105000):
    b_, f_ = ratchet_base(c); m = (g.h0 >= c) & (g.h0 < c+105000)
    hh = g.hm[m].values; fl = b_/1e21/(sub(hh)+f_); BT.append((hh, fl, float((g.zh[m].values < fl).mean())))
WF = pd.DataFrame(FC['walk_forward_detail'])
def ratchet_wf(cut, H=210000):
    c = int(g.h0[g.h0 >= cut].iloc[0]); b_, f_ = ratchet_base(c); m = (g.h0 >= c) & (g.h0 < c+H)
    gap = np.log10(g.zh[m].values) - np.log10(b_/1e21/(sub(g.hm[m].values)+f_)); return (gap < 0).mean()*100, gap.min()
# Krueger-style: 105k lows (start 105k), pure power law
d = g[g.h0 >= 105000].copy(); d['win'] = (d.hm//105000).astype(int); L = d.loc[d.groupby('win').y.idxmin()]
b, a = np.polyfit(L.x, L.y, 1)
BG = '#fbfaf6'; OR = '#e69500'; BL = '#1f5fa8'; GR = '#888'
plt.rcParams.update({'font.size': 13, 'font.family': 'DejaVu Sans'})
EV = [  # (block, label) verified dates mapped to heights
 (55224, 'GPU mining released (Hanyecz, 10 May 2010)'),
 (97834, 'First pool-mined block, Slush (16 Dec 2010)'),
 (125180, 'Open-source FPGA miner (20 May 2011)'),
 (210000, 'Halving 1 (28 Nov 2012)'),
 (218661, 'First ASIC, Avalon, hashing (30 Jan 2013)'),
 (415889, 'Antminer S9 ships (12 Jun 2016)'),
 (420000, 'Halving 2 (9 Jul 2016)'),
 (500458, 'Record fee spike (22 Dec 2017)'),
 (630000, 'Halving 3 (11 May 2020)'),
 (689472, 'China mining ban: record −28% difficulty (3 Jul 2021)'),
 (768280, 'Core Scientific files Chapter 11 (21 Dec 2022)'),
 (772871, 'Ordinals launch (21 Jan 2023)'),
 (840000, 'Halving 4 + Runes fee spike (20 Apr 2024)'),
 (846263, 'Miners pivot to AI: Core Scientific–CoreWeave (3 Jun 2024)'),
]
EXACT = {97834, 210000, 420000, 630000, 689472, 840000}
def xaxis(ax, lo, hi, ticks):
    ax.set_xscale('log'); ax.set_xlim(lo, hi); ax.xaxis.set_major_locator(FixedLocator(ticks)); ax.xaxis.set_minor_locator(NullLocator())
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: (f'{v/1e6:.1f}M'.replace('.0M', 'M')) if v >= 1e6 else f'{v/1e3:.0f}k'))
def zfmt(v, _):
    if v >= 1e6: return f'{v/1e6:g}M'
    if v >= 1e3: return f'{v/1e3:g}k'
    if v >= 1: return f'{v:g}'
    return f'$10^{{{int(round(np.log10(v)))}}}$'
# ---------------- HERO ----------------
fig = plt.figure(figsize=(13, 9.6), dpi=160); fig.patch.set_facecolor(BG)
ax = fig.add_axes([0.075, 0.30, 0.9, 0.58]); ax.set_facecolor(BG)
ax.plot(g.hm, g.zh, color=OR, lw=1.3, zorder=3, label='Work per bitcoin earned (subsidy + fees), each difficulty period')
xx = np.logspace(np.log10(40000), np.log10(2.1e6), 300)
ax.plot(xx, 10**(a+b*np.log10(xx)), color=GR, lw=1.6, ls='--', zorder=2, label=f'One power law through the 105k-block lows (slope {b:.1f}): overshot later lows 6–8×')
ax.scatter(L.hm, L.zh, s=38, color='white', edgecolor='#555', lw=1.2, zorder=4, label='Lowest point in each 105,000-block half epoch')
hf = np.arange(TIP-420000, TIP, 500); hp = np.arange(TIP, 2.1e6, 500)
ax.plot(hf, floor(hf), color=BL, lw=2.4, zorder=5, label=f'Trend: 8-year difficulty trend (slope {PL[1]:.2f}, 5th pct) ÷ block reward')
ax.plot(hp, floor(hp), color=BL, lw=2.4, ls=(0, (4, 2)), zorder=5)
GN = '#2a7d4f'
for i_, (hh, fl, br) in enumerate(BT):
    ax.plot(hh, fl, color=GN, lw=2.0, zorder=5, label='Ratchet floor: lowest work per block of the prior 105k blocks ÷ reward (back-tested since 2013: never breached)' if i_ == 0 else None)
ax.plot(hp, ratchet(hp), color=GN, lw=2.0, ls=(0, (4, 2)), zorder=5)
ax.fill_between(hp, ratchet(hp), floor(hp), color=BL, alpha=.10, lw=0, zorder=1)
ax.scatter([TIP], [g.zh.iloc[-1]], marker='D', s=60, color='black', zorder=6)
ax.annotate(f'Now: ~{g.zh.iloc[-1]:,.0f} ZH per bitcoin\n(block {TIP:,})', (TIP, g.zh.iloc[-1]), xytext=(TIP*0.55, 3e4), fontsize=10.5, ha='center', arrowprops=dict(arrowstyle='->', color='#333'))
f46, l46 = floor(np.array([H46]))[0], ratchet(np.array([H46]))[0]
ax.axvline(H46, color='#444', lw=.8, zorder=0)
ax.text(H46*0.975, 3e-6, f'~2046 (block 2.03M)\ntrend: ~{f46/1e3:,.0f}k ZH\nratchet floor: ~{l46/1e3:,.1f}k ZH', ha='right', fontsize=10, bbox=dict(boxstyle='round,pad=.35', fc='white', ec='#bbb'))
for i, (h, lab) in enumerate(EV, 1):
    ax.axvline(h, color='#b9b2a3', lw=.8, ls=(0, (2, 2)), zorder=0)
    ax.text(h, 10**(7.25 + 0.55*((i-1) % 2)), str(i), ha='center', va='center', fontsize=8.5, color='white', fontweight='bold',
            bbox=dict(boxstyle='circle,pad=.25', fc='#6b6253', ec='none'), zorder=7, clip_on=False)
MODEL_TXT = ("The model   (h = block height, ZH = 10$^{21}$ hashes)\n"
  "Work per bitcoin  =  $\\Sigma$(difficulty $\\times$ 2$^{32}$) / BTC earned (subsidy + fees)\n"
  "Ratchet floor  =  min work per block over prior 105,000 blocks / scheduled reward\n"
  "      no fitted slope; back-tested from 328 starts, never breached\n"
  "Trend:  log$_{10}$(hashes per block) = $-$11.195 + 5.855$\\cdot$log$_{10}$h, shifted $-$0.113, / reward\n"
  "      slope $\\pm$ 0.24 (HAC SE), R$^2$ = 0.97, n = 211 periods (last 420k blocks)\n"
  "Single power law (105k lows):  log$_{10}$(ZH) = $-$70.07 + 12.17$\\cdot$log$_{10}$h\n"
  "      slope $\\pm$ 0.75, R$^2$ = 0.97, n = 9; overshot later lows 6$-$8$\\times$")
ax.text(0.015, 0.975, MODEL_TXT, transform=ax.transAxes, va='top', ha='left', fontsize=8.6, linespacing=1.45, color='#222', zorder=8,
        bbox=dict(boxstyle='round,pad=.55', fc='white', ec='#999', lw=.8, alpha=.96))
xaxis(ax, 40000, 2.15e6, [5e4, 1e5, 2e5, 3e5, 5e5, 7e5, 1e6, 1.5e6, 2e6])
ax.set_yscale('log'); ax.set_ylim(1e-12, 1e7); ax.yaxis.set_major_locator(FixedLocator([10.0**k for k in range(-12, 8, 2)])); ax.yaxis.set_major_formatter(FuncFormatter(zfmt))
ax.set_xlabel('Block height (log scale)'); ax.set_ylabel('Zettahashes per bitcoin earned (log scale)')
for s_ in ['top', 'right']: ax.spines[s_].set_visible(False)
ax.grid(axis='y', color='#e8e4da'); ax.legend(loc='lower right', fontsize=9.2, framealpha=.95)
fig.text(0.075, 0.955, 'What a bitcoin costs, priced in work', fontsize=23, fontweight='bold')
fig.text(0.075, 0.925, 'Hashes the network spent per bitcoin earned, from every block header. No dollars, no calendar.  1 ZH = 10²¹ hashes.', fontsize=11.5, color='#333')
# event key
k1 = EV[:7]; k2 = EV[7:]
for col, items, start in [(0.075, k1, 1), (0.53, k2, 8)]:
    for j, (h, lab) in enumerate(items):
        fig.text(col, 0.215 - j*0.027, f'{start+j:>2}', fontsize=9.5, color='white', fontweight='bold', bbox=dict(boxstyle='circle,pad=.2', fc='#6b6253', ec='none'))
        fig.text(col+0.022, 0.215 - j*0.027, f'{lab}  ·  block {"" if h in EXACT else "≈"}{h:,}', fontsize=9.6, color='#333', va='bottom')
fig.text(0.075, 0.012, 'Data: block headers 0–978,074 via mempool.space. Trend, floor and projections are estimates; fees held near recent levels. Not investment advice.', fontsize=8.5, color='#666')
fig.savefig('../proposal/hero_work_per_bitcoin.png', facecolor=BG); plt.close(fig)

# ---------------- ROBUSTNESS ----------------
fig, axs = plt.subplots(1, 3, figsize=(17.5, 6.2), dpi=160, gridspec_kw=dict(width_ratios=[0.95, 0.95, 1.2])); fig.patch.set_facecolor(BG)
loc = pd.DataFrame(FC['local_slope']); a0 = axs[0]; a0.set_facecolor(BG)
labs = ['2010–12\nCPU, GPU,\nFPGA', '2012–16\nASICs\narrive', '2016–20\nS9 era', '2020–24\nChina ban', '2024–now\nAI pivot']
a0.bar(range(len(loc)), loc.difficulty_slope, color=[GR, GR, BL, BL, BL]); [a0.text(i, v+0.3, f'{v:.1f}', ha='center', fontsize=11) for i, v in enumerate(loc.difficulty_slope)]
a0.set_xticks(range(len(loc))); a0.set_xticklabels(labs, fontsize=9.5); a0.set_title('1. Hashing growth is slowing\nlog-log slope of difficulty within each halving era', fontsize=12, loc='left')
ws = pd.DataFrame(FC['window_sensitivity']); a1 = axs[1]; a1.set_facecolor(BG)
lbl = [(f'{w/1e3:g}k' if w != 2016 else '2k') + f'\nn={n}' for w, n in zip(ws.window, ws.n)]
a1.bar(range(len(ws)), ws.slope, color=OR); [a1.text(i, v+0.15, f'{v:.1f}', ha='center', fontsize=10) for i, (v, n) in enumerate(zip(ws.slope, ws.n))]
a1.set_ylim(0, 15.5); a1.set_xticks(range(len(ws))); a1.set_xticklabels(lbl, fontsize=9); a1.set_xlabel('Window size (blocks)')
a1.set_title('2. Window size barely matters\nslope of a single power law through the lows', fontsize=12, loc='left')
w_ = WF[(WF.cut >= 525000) & (WF.H == 210000)]
agg = w_.groupby('model').agg(br=('breach_pct', 'mean'), mae=('low_err', lambda v: np.abs(v).mean()))
pick = [('Lows 105,000 pl', 'Line through 105k lows (PlanC)'), ('Lows 50,000 pl', 'Line through 50k lows (Krueger)'),
        ('Lows 2,016 pl', 'Line through every-epoch lows'), ('Quantile 5% pl [105k+]', '5% quantile regression'),
        ('Difficulty pl [last 420k] ÷ subsidy schedule − q05', 'Trend: 8-yr difficulty ÷ reward')]
vals = [float(agg.loc[m, 'br']) for m, _ in pick]; names = [p[1] for p in pick]
rw = [ratchet_wf(c) for c in (525000, 630000, 735000, 840000)]
vals.append(float(np.mean([r[0] for r in rw]))); names.append('Ratchet floor: prior-105k low ÷ reward')
a2 = axs[2]; a2.set_facecolor(BG); yy = np.arange(len(vals))[::-1]
a2.barh(yy, vals, color=[GR, GR, GR, GR, BL, '#2a7d4f'])
[a2.text(v+1.2, y, f'{v:.0f}%' + ('  (never)' if v == 0 else ''), va='center', fontsize=10.5, color='#2a7d4f' if v == 0 else '#222', fontweight='bold' if v == 0 else 'normal') for y, v in zip(yy, vals)]
a2.set_yticks(yy); a2.set_yticklabels(names, fontsize=9.8); a2.set_xlim(0, 112); a2.set_xlabel('Breached (% of next 210k blocks)')
a2.set_title('3. Out of sample (cuts at 525k–840k):\nhow often each line was breached', fontsize=12, loc='left')
print('ratchet wf', rw)
for a_ in axs:
    for s_ in ['top', 'right']: a_.spines[s_].set_visible(False)
fig.suptitle('How robust is the curve?', x=0.02, ha='left', fontsize=18, fontweight='bold'); fig.tight_layout(rect=(0, 0, 1, 0.94))
fig.savefig('../proposal/robustness.png', facecolor=BG); plt.close(fig)

# ---------------- WORK -> ENERGY ----------------
fig, ax = plt.subplots(figsize=(12, 6.8), dpi=160); fig.patch.set_facecolor(BG); ax.set_facecolor(BG)
e_fleet = g.zh*1e21*g.jf*1e-12/3.6e9          # MWh per BTC
e_lo = g.zh*1e21*g.jx*1e-12/3.6e9; e_hi = 3*e_lo
ax.fill_between(g.hm, e_lo, e_hi, color=OR, alpha=.25, lw=0, label='Range: best shipping miner to 3× worse (estimate)')
ax.plot(g.hm, e_fleet, color=OR, lw=1.8, label='Energy per bitcoin earned, fleet-average efficiency (estimate)')
land = g.zh*1e21*8.6e-16/3.6e9
ax.plot(g.hm, land, color='#7a3b8f', lw=1.4, ls='--', label='Thermodynamic (Landauer) floor at the same work')
ax.annotate(f'Now: ~{e_fleet.iloc[-1]/1e3:,.2f} GWh per bitcoin\n≈{np.log10(e_fleet.iloc[-1]/land.iloc[-1]):.1f} orders of magnitude above the Landauer floor', (TIP, e_fleet.iloc[-1]), xytext=(420000, 1e-9), fontsize=10.5, arrowprops=dict(arrowstyle='->'))
for h in [210000, 420000, 630000, 840000]: ax.axvline(h, color='#c9c4b8', lw=.8, ls=(0, (2, 2)))
xaxis(ax, 100000, 1.0e6, [1e5, 2e5, 3e5, 5e5, 7e5, 1e6]); ax.set_yscale('log'); ax.set_ylim(1e-14, 1e6)
ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f'{v:,.0f} MWh' if v >= 1 else f'{v:g} MWh' if v >= 1e-3 else f'$10^{{{int(round(np.log10(v)))}}}$'))
ax.set_xlabel('Block height (log scale)'); ax.set_ylabel('Megawatt-hours per bitcoin earned (log scale)')
for s_ in ['top', 'right']: ax.spines[s_].set_visible(False)
ax.grid(axis='y', color='#e8e4da'); ax.legend(loc='upper left', fontsize=9.6, framealpha=.95)
fig.text(0.075, 0.95, 'Translating work into energy', fontsize=19, fontweight='bold')
fig.text(0.075, 0.915, 'Energy per bitcoin = work per bitcoin × joules per hash. The work is measured; the joules per hash is estimated.', fontsize=11, color='#333')
fig.subplots_adjust(top=0.89, left=0.1, right=0.97, bottom=0.1); fig.savefig('../results/work_to_energy.png', facecolor=BG)
print('ratchet now', ratchet(np.array([TIP]))[0], 'backtest breaches', [round(x[2],3) for x in BT]); print('krueger-style', a, b, 'floor2046', f46, 'flat2046', l46, 'energy now MWh', e_fleet.iloc[-1], 'landauer orders', np.log10(e_fleet.iloc[-1]/land.iloc[-1]))
