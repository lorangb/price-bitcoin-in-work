import os; os.chdir(os.path.dirname(os.path.abspath(__file__)))  # run from anywhere; paths are repo-relative
"""Simple charts for the short post: hero (work per bitcoin + ratchet floor) and drawdown bars."""
import pandas as pd, numpy as np, json, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.ticker import FixedLocator, FuncFormatter
g = pd.read_csv('../data/segments.csv'); g = g[g.h0 >= 32256].reset_index(drop=True)
MR = json.load(open('../results/model_results.json')); RR = json.load(open('../results/ratchet_results.json'))
TIP = int(g.h1.max()); FEE = MR['fee_now']; PL = MR['recent_params']; QL = MR['recent_q05']
sub = lambda h: 50/2**np.floor(np.asarray(h, float)/210000)
g['fb'] = g.fee/g.n
def base(c, tw=105000):
    p = (g.h0 < c) & (g.h0 >= c-tw); return float(g.wblk[p].min()), float(np.average(g.fb[p], weights=g.n[p]))
# ratchet floor as it stood at each difficulty period since the first ASICs (2013)
rf = [(r.h0, r.h1, (lambda b, f: b/1e21/(sub(r.hm)+f))(*base(r.h0))) for r in g.itertuples() if r.h0 >= 218000]
RB, RF = base(TIP+1); ratchet_fwd = lambda h: RB/1e21/(sub(h)+RF)
trend = lambda h: 10**(PL[0] + PL[1]*np.log10(h) + QL - 21)/(sub(h)+FEE)
BG = '#fbfaf6'; OR = '#d98200'; GN = '#1f7a4a'; BL = '#4a78b5'; INK = '#222'
plt.rcParams.update({'font.size': 15, 'font.family': 'DejaVu Sans'})
YEAR = {32256: '2010', 210000: '2012', 420000: '2016', 630000: '2020', 840000: '2024', 1050000: '2028'}
# ---------------- HERO ----------------
fig, ax = plt.subplots(figsize=(12, 7.6), dpi=160); fig.patch.set_facecolor(BG); ax.set_facecolor(BG)
fig.subplots_adjust(left=0.1, right=0.97, top=0.84, bottom=0.13)
for h in [210000, 420000, 630000, 840000, 1050000]:
    ax.axvline(h, color='#d8d2c4', lw=1, zorder=0)
    ax.text(h, 4e-13, 'halving' if h <= TIP else 'next halving', ha='center', va='bottom', fontsize=11, color='#9a917f', bbox=dict(fc=BG, ec='none', pad=1))
ax.plot(g.hm, g.zh, color=OR, lw=2.6, zorder=4)
ax.plot([a for a, _, _ in rf] + [TIP], [v for _, _, v in rf] + [rf[-1][2]], color=GN, lw=2.6, zorder=3, drawstyle='steps-post')
hp = np.arange(TIP, 1.1e6, 500)
ax.plot(hp, ratchet_fwd(hp), color=GN, lw=2.2, ls=(0, (3, 2)), zorder=3)
ax.plot(hp, trend(hp), color=BL, lw=1.4, ls=(0, (1, 2)), zorder=2, alpha=.9)
ax.text(1.095e6, trend(1.095e6)*1.6, 'trend (a guide)', color=BL, fontsize=11.5, ha='right', va='bottom')
# direct labels
ax.text(330000, 2e-1, 'What a bitcoin cost\nin work', color=OR, fontsize=15, fontweight='bold', ha='right')
ax.text(440000, 1e-5, 'Ratchet floor', color=GN, fontsize=15, fontweight='bold', ha='left')
ax.text(440000, 3e-6, 'the lowest work per block of the prior\n~2 years, divided by the reward.\nNever breached since 2013.', color=GN, fontsize=11.5, ha='left', va='top')
# today
zn = float(g.zh.iloc[-1]); fl = rf[-1][2]
ax.scatter([TIP], [zn], s=70, color=INK, zorder=6)
ax.annotate(f'Today: {zn:,.0f} ZH per bitcoin\nfloor: {RR["today"]["ratchet_floor_zh"]:,.0f} ZH, the closest ever', (TIP, zn), xytext=(700000, 1.2e3),
            fontsize=13, ha='center', va='center', arrowprops=dict(arrowstyle='->', color='#444', lw=1.2, connectionstyle='arc3,rad=-0.2'),
            bbox=dict(boxstyle='round,pad=.4', fc='white', ec='#bbb'))
# key events, placed on the curve
zh_at = lambda h: float(np.interp(h, g.hm, g.zh))
EV = [(55224, 'GPU mining\n2010', (150000, 1e-10)), (218661, 'First ASIC\nchips, 2013', (150000, 1e-3)),
      (689472, 'China bans\nmining, 2021', (700000, 3e-3)),
      (843000, 'Runes fee spike;\nminers start selling\npower to AI, 2024', (930000, 2e-5))]
for h, lab, (tx, ty) in EV:
    ax.scatter([h], [zh_at(h)], s=28, color='white', edgecolor=INK, lw=1.2, zorder=5)
    ax.annotate(lab, (h, zh_at(h)), xytext=(tx, ty), fontsize=11.5, color='#444', ha='center', va='center',
                arrowprops=dict(arrowstyle='-', color='#999', lw=.9))
ax.set_yscale('log'); ax.set_ylim(2e-13, 1e4); ax.set_xlim(20000, 1.1e6)
ax.yaxis.set_major_locator(FixedLocator([1e-12, 1e-8, 1e-4, 1, 1e4]))
ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: {1e-12: '10⁻¹²', 1e-8: '10⁻⁸', 1e-4: '10⁻⁴', 1: '1', 1e4: '10,000'}.get(v, '')))
ax.xaxis.set_major_locator(FixedLocator(list(YEAR))); ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f'{int(v/1000)}k\n{YEAR.get(int(v), "")}' if v > 40000 else f'\n{YEAR.get(int(v), "")}'))
ax.set_ylabel('Zettahashes per bitcoin (log scale)', fontsize=13); ax.set_xlabel('Block height (approximate year)', fontsize=13)
ax.tick_params(labelsize=12)
for s in ['top', 'right']: ax.spines[s].set_visible(False)
ax.grid(axis='y', color='#ebe6db', zorder=0)
fig.text(0.1, 0.94, 'What a bitcoin costs, in work', fontsize=26, fontweight='bold', color=INK)
fig.text(0.1, 0.895, 'Hashes the network spent per bitcoin earned, read from every block. 1 zettahash (ZH) = 10²¹ hashes.', fontsize=12.5, color='#444')
fig.text(0.1, 0.015, 'Data: block headers 0–978,074 (mempool.space). Dashed lines are projections, not forecasts. Not investment advice.', fontsize=9.5, color='#777')
fig.savefig('../proposal/hero.png', facecolor=BG); plt.close(fig)
# ---------------- DRAWDOWNS ----------------
dd = RR['drawdowns']; labs = ['2011', '2013–15', '2017–18', '2021–22', '2025–26']
pr = [-100*d['price_drawdown'] for d in dd]; df_ = [-100*d['difficulty_drawdown'] for d in dd]
fig, ax = plt.subplots(figsize=(11, 5.6), dpi=160); fig.patch.set_facecolor(BG); ax.set_facecolor(BG)
fig.subplots_adjust(left=0.07, right=0.98, top=0.8, bottom=0.12)
x = np.arange(len(labs)); w = 0.38
b1 = ax.bar(x-w/2, pr, w, color='#c9c2b3', label='Dollar price'); b2 = ax.bar(x+w/2, df_, w, color=OR, label='Work per block (difficulty)')
for bars in (b1, b2):
    for r in bars: ax.text(r.get_x()+r.get_width()/2, r.get_height()+1.5, f'−{r.get_height():.0f}%', ha='center', va='bottom', fontsize=13)
ax.set_xticks(x); ax.set_xticklabels(labs, fontsize=14); ax.set_ylim(0, 105); ax.set_yticks([])
ax.invert_yaxis(); ax.xaxis.tick_top()
for s in ['top', 'right', 'left', 'bottom']: ax.spines[s].set_visible(False)
ax.legend(loc='lower right', fontsize=13, frameon=False)
fig.text(0.07, 0.93, 'In every bust, work gave back far less than price', fontsize=21, fontweight='bold', color=INK)
fig.text(0.07, 0.875, 'Largest peak-to-trough fall in each bitcoin bust', fontsize=13, color='#444')
fig.savefig('../proposal/drawdowns.png', facecolor=BG); plt.close(fig)
print('ok', fl, RR['today'])
# ---------------- POWER-LAW HERO (log-log) ----------------
d = g[g.h0 >= 105000].copy(); d['win'] = (d.hm//105000).astype(int); L = d.loc[d.groupby('win').zh.idxmin()]
pb, pa = np.polyfit(np.log10(L.hm), np.log10(L.zh), 1)
fig, ax = plt.subplots(figsize=(12, 7.8), dpi=160); fig.patch.set_facecolor(BG); ax.set_facecolor(BG)
fig.subplots_adjust(left=0.1, right=0.96, top=0.84, bottom=0.17)
for h in [210000, 420000, 630000, 840000, 1050000]:
    ax.axvline(h, color='#d8d2c4', lw=1, zorder=0, ls='-' if h <= TIP else (0, (3, 3)))
ax.text(210000, 2.2e-13, 'halvings', ha='left', va='bottom', fontsize=11, color='#9a917f')
xx = np.logspace(np.log10(9e4), np.log10(1.1e6), 200)
ax.plot(xx, 10**(pa + pb*np.log10(xx)), color='#6d6d6d', lw=1.8, ls=(0, (6, 3)), zorder=2)
ax.plot(g.hm, g.zh, color=OR, lw=2.6, zorder=4)
ax.plot([a for a, _, _ in rf] + [TIP], [v for _, _, v in rf] + [rf[-1][2]], color=GN, lw=2.6, zorder=3, drawstyle='steps-post')
ax.plot(hp, ratchet_fwd(hp), color=GN, lw=2.2, ls=(0, (3, 2)), zorder=3)
ax.scatter(L.hm, L.zh, s=60, color='white', edgecolor='#555', lw=1.6, zorder=5)
# direct labels
ax.text(150000, 1e-1, 'What a bitcoin cost\nin work', color=OR, fontsize=15, fontweight='bold', ha='right', va='center')
PLX = 340000; PLLAB = (PLX, 10**(pa + pb*np.log10(PLX))/150)
ax.text(255000, 2e-11, 'Ratchet floor', color=GN, fontsize=15, fontweight='bold', ha='left')
ax.text(255000, 1e-11, 'lowest work per block of the prior\n~2 years ÷ reward. Never breached.', color=GN, fontsize=11.5, ha='left', va='top')
ax.text(98000, 2e-7, 'lows of each\n105,000 blocks', color='#555', fontsize=11.5, ha='right', va='center')
ax.annotate('', (L.hm.iloc[0]*0.97, L.zh.iloc[0]*2), xytext=(99000, 2e-7), arrowprops=dict(arrowstyle='-', color='#999', lw=.9))
ax.scatter([TIP], [zn], s=80, color=INK, zorder=7)
# energy translation: work x that era's estimated fleet J/TH (estimate, not on-chain)
EN = '#8c5a2b'; J_LO, J_MID, J_HI = 15.0, 19.0, 22.0; HOME_KWH = 10791   # EIA 2022 avg US residential customer
gwh = lambda zh_, j: zh_*j/3600                      # ZH x J/TH -> GWh  (1e21 H x 1e-12 J/H / 3.6e12 J/GWh)
jf_at = lambda h: float(np.interp(h, g.hm, g.jf))
def efmt(kwh):
    return f'≈ {kwh:,.0f} kWh' if kwh < 1e3 else (f'≈ {kwh/1e3:,.0f} MWh' if kwh < 1e6 else f'≈ {kwh/1e6:.1f} GWh')
E_NOW = (gwh(zn, J_LO), gwh(zn, J_MID), gwh(zn, J_HI)); HOMES = E_NOW[1]*1e6/HOME_KWH
ax.annotate(f'Today: {zn:,.0f} ZH per bitcoin\n≈ {E_NOW[1]:.0f} GWh ({E_NOW[0]:.1f}–{E_NOW[2]:.1f}): a year of\npower for ~{round(HOMES, -1):.0f} US homes\nfloor: {RR["today"]["ratchet_floor_zh"]:,.0f} ZH, the closest ever', (TIP, zn), xytext=(210000, 1.2e3),
            fontsize=13, ha='center', va='center', arrowprops=dict(arrowstyle='->', color='#444', lw=1.2, connectionstyle='arc3,rad=-0.15'),
            bbox=dict(boxstyle='round,pad=.4', fc='white', ec='#bbb'))
EVL = [(55224, 'GPU mining\n2010', (70000, 1e-5)), (218661, 'First ASIC\nchips, 2013', (190000, 1e-3)),
       (689472, 'China bans\nmining, 2021', (560000, 1e-5)),
       (843000, 'Runes fee spike;\nminers sell\npower to AI, 2024', (900000, 1e-8))]
for h, (tx, ty) in [(218661, (190000, 1e-3)), (689472, (560000, 1e-5))]:
    ax.text(tx, ty/14, efmt(zh_at(h)*jf_at(h)/3600*1e6) + ' per bitcoin', color=EN, fontsize=11, style='italic', ha='center', va='center')
ax.scatter([500458], [zh_at(500458)], s=28, color='white', edgecolor=INK, lw=1.2, zorder=6)
ax.annotate(f'2017\n{efmt(zh_at(500458)*jf_at(500458)/3600*1e6)} per bitcoin', (500458, zh_at(500458)), xytext=(285000, 6e-1), fontsize=11, color=EN, style='italic',
            ha='center', va='center', arrowprops=dict(arrowstyle='-', color='#999', lw=.9, shrinkA=10))
for h, lab, (tx, ty) in EVL:
    ax.scatter([h], [zh_at(h)], s=28, color='white', edgecolor=INK, lw=1.2, zorder=6)
    ax.annotate(lab, (h, zh_at(h)), xytext=(tx, ty), fontsize=11.5, color='#444', ha='center', va='center',
                arrowprops=dict(arrowstyle='-', color='#999', lw=.9, shrinkA=8))
ax.set_xscale('log'); ax.set_yscale('log'); ax.set_xlim(40000, 1.12e6); ax.set_ylim(1e-13, 1e5)
ax.text(1.1e6, 4e4, 'power law through the lows', color='#555', fontsize=13, ha='right', va='center')
XT = {50000: '50k\n2010', 100000: '100k\nlate 2010', 210000: '210k\n2012', 420000: '420k\n2016', 630000: '630k\n2020', 1050000: '1.05M\n2028'}
ax.xaxis.set_major_locator(FixedLocator(list(XT))); ax.xaxis.set_minor_locator(FixedLocator([]))
ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: XT.get(int(round(v)), '')))
ax.yaxis.set_major_locator(FixedLocator([1e-12, 1e-8, 1e-4, 1, 1e4])); ax.yaxis.set_minor_locator(FixedLocator([]))
ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: {1e-12: '10⁻¹²', 1e-8: '10⁻⁸', 1e-4: '10⁻⁴', 1: '1', 1e4: '10,000'}.get(v, '')))
ax.set_ylabel('Zettahashes per bitcoin (log scale)', fontsize=13); ax.set_xlabel('Block height, log scale (approximate year)', fontsize=13)
ax.tick_params(labelsize=12)
for s in ['top', 'right']: ax.spines[s].set_visible(False)
ax.grid(axis='y', color='#ebe6db', zorder=0)
fig.text(0.1, 0.94, 'What a bitcoin costs, in work', fontsize=26, fontweight='bold', color=INK)
fig.text(0.1, 0.895, 'Hashes the network spent per bitcoin earned, read from every block. 1 zettahash (ZH) = 10²¹ hashes.', fontsize=12.5, color='#444')
fig.text(0.1, 0.058, 'The single power-law line fits the past lows but, tested out of sample, overshot later lows by 6–8× (see appendix). The ratchet floor is the testable rule.', fontsize=10, color='#666')
fig.text(0.1, 0.035, 'Energy (italic) = work × each era’s estimated fleet efficiency (~19 J/TH today, 15–22); not on-chain. Homes: EIA 2022, 10,791 kWh/yr.', fontsize=10, color=EN)
fig.text(0.1, 0.012, 'Data: block headers 0–978,074 (mempool.space). Dashed lines are projections, not forecasts. Not investment advice.', fontsize=9.5, color='#777')
fig.savefig('../proposal/hero_powerlaw.png', facecolor=BG); plt.close(fig)
print('powerlaw', pa, pb, len(L)); print('energy now GWh', E_NOW, 'homes', HOMES, [ (h, zh_at(h)*jf_at(h)/3600*1e6) for h in (218661, 500458, 689472)])
