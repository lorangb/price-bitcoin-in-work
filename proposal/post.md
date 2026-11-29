---
title: "Price Bitcoin in Work, Not Dollars"
subtitle: "A proposal to measure what a bitcoin costs in the protocol's own unit, and what that says about the dollar price"
author: Bart Lorang
---

# Price Bitcoin in Work, Not Dollars

*A proposal to measure what a bitcoin costs in the protocol's own unit, and what that says about the dollar price.*

## Executive summary

- **The proposal:** measure bitcoin's cost of production in the protocol's own unit, work (hashes per bitcoin earned), and treat dollars as a translation. Every block header records it exactly, and anyone can check it.
- **Why work:** the difficulty adjustment re-prices a block's work every 2,016 blocks, and the halving cuts the reward every 210,000. Hashes can only be produced by spending energy. In physics, work and energy share one unit, the joule, so hashes are a ledger of joules spent, at an exchange rate that keeps falling as chips improve.
- **What it shows:** a bitcoin costs about 198 zettahashes today. Measured in work, the cost is far steadier than the dollar price. Difficulty's worst drawdown was −45%, against −77% to −93% for price in the four major busts, and since ASICs arrived difficulty has never been lower two years later.
- **Two lines I propose:**
  - A **ratchet floor**: the prior two-year low in work per block, divided by the reward. It has never been breached in back-tests, and it sits at about 147 ZH today, the thinnest margin since ASICs.
  - A **trend**: the eight-year difficulty trend divided by the reward, about 185 ZH. It's a guide, not a floor.
- **Dollars:** the falling dollar cost of a hash accounts for roughly three-quarters of the gap between the work and dollar power laws.
- **Limits:** price leads and work follows. The floor is a convergence point, not a cause. By 2046 my scenarios span roughly 3,700 to 350,000 ZH.

![What a bitcoin costs, priced in work](hero_work_per_bitcoin.png)

> **The model** (h = block height; 1 ZH = 10²¹ hashes; full details in Method)
>
> - **Work per bitcoin** = Σ(difficulty × 2³²) ÷ BTC earned (subsidy + fees), per 2,016-block difficulty period. *Measured, not fitted. It's the expected hash count, so per-period noise is about 2.2%.*
> - **Ratchet floor** = minimum work per block over the prior 105,000 blocks ÷ scheduled reward (subsidy + recent average fees). *No fitted slope. Back-tested from 328 starting points (next 105k blocks) and 275 (next 210k): never breached. But the starts overlap, and it holds only while hashing keeps growing.*
> - **Trend:** log₁₀(hashes per block) = −11.195 + 5.855 · log₁₀(h), shifted −0.113 (5th percentile), ÷ block reward. *Slope 5.855 ± 0.244 (HAC SE), R² = 0.97, n = 211 difficulty periods (the last 420,000 blocks). The window was chosen after looking at the data, and out of sample later blocks fell below it 46% of the time, so it's a guide, not a floor.*
> - **For comparison, a single power law through the 105,000-block lows:** log₁₀(ZH per bitcoin) = −70.07 + 12.17 · log₁₀(h). *Slope 12.17 ± 0.75, R² = 0.97, n = 9. Out of sample it overshot later lows by 6–8×.*
>
> Code and data: github.com/lorangb/price-bitcoin-in-work (private for now).

On my [Bitcoin page](https://bartlorang.com/bitcoin) I wrote that mining takes serious computing power, electricity and specialized equipment, "much like mining gold, which acts as a kind of price floor." This post sharpens that idea into a proposal I'd like people to test: **stop measuring what a bitcoin costs in dollars, and measure it in work.**

## Work is the protocol's own unit

Every block header carries a difficulty target, and the target fixes how many hashes the network expects to spend to find that block. Add those up and divide by what the miners earned (subsidy plus fees) and you get **work per bitcoin**. It's computed exactly from the targets, not estimated from block times, so it doesn't matter whether a block took three minutes or thirty. The protocol prices work per block, not per day.

The idea of pricing things in computation is older than bitcoin. Proof-of-work began in 1992 as "pricing via processing": Dwork and Naor proposed that email senders pay in computation to deter spam. Bitcoin took that price and made it money.

"Proof-of-work" is a computer-science term, but it rests on physics. A hash can only be produced by dissipating energy, and the joule is the unit of both work and energy. A hash is not a fixed amount of energy, though. The exchange rate, joules per hash, falls as chips improve; I estimate the fleet at about 19 joules per terahash today. And it can't fall to zero: Landauer's principle sets a minimum energy for irreversible computation, and today's miners sit about four orders of magnitude above it. So hashes are best read as a ledger of energy spent, at whatever efficiency the hardware of the day allowed. As far as I know, bitcoin is the first money whose cost of production is recorded in every block, in its own unit, and verifiable by anyone.

Today that cost is about **198 zettahashes per bitcoin** (a zettahash is 10²¹ hashes). The chart above plots it for every two-week difficulty period since 2010, with block height as the only clock. The numbered markers tie the curve to mining history: GPUs, FPGAs, the first ASICs, the halvings, the 2021 China ban, the 2022 bankruptcies, Ordinals and Runes, and miners selling power to AI data centers.

## Three markets, one identity

**The market for work.** Each block pays a fixed subsidy, 3.125 BTC today, plus fees. Every 2,016 blocks, about two weeks, the difficulty adjustment re-prices a block's work based on how much work showed up. Difficulty is the clearing price, written into every header.

**The market for energy.** Work is made from electricity priced in thousands of local markets. Anyone can buy chips; miners compete on the price of the joules they can find.

**The market for dollars.** Roughly:

> **dollars per bitcoin ≈ work per bitcoin × energy per unit of work × dollars per unit of energy**, plus machines, sites, capital and margin.

This is an identity about units, not a claim about what causes what. Only the first term is measured exactly, by the chain. The other two are estimates from outside it. In that sense the dollar price is a translation. My own view goes further: in the long run, everything gets priced in energy. That's a worldview, though, not something this data proves.

## What a production-cost floor can and can't mean

Commodities have cost floors because supply responds. Gold miners report an "all-in sustaining cost" because investors treat it as the level below which supply eventually shrinks. Oil shows how soft such floors are: on April 20, 2020, front-month WTI futures settled at −$37.63 a barrel, high-cost supply shut in, and prices recovered.

Bitcoin's supply can't respond. When price falls, the least efficient miners switch off, difficulty drops, and the cost of a coin falls *with* the price. So production cost can't hold the price up. Adam Hayes proposed marginal cost as bitcoin's anchor. But Ladislav Kristoufek found that price and mining costs share a long-run equilibrium in which costs do most of the adjusting, and Fantazzini and Kolodin found that causality runs from price to hashrate. **Price leads; work follows.** I'm not claiming work causes price.

What survives is stickiness. Mining hardware is a sunk cost, so a machine keeps hashing until price falls below its *power bill*, not its full cost. That makes work far steadier than price:

| Cycle | Price drawdown | Difficulty drawdown |
|---|---|---|
| 2011 | −93% | −37% |
| 2013–15 | −85% | −6% |
| 2017–18 | −83% | −32% |
| 2021–22 | −77% | −45% |
| 2025–26 | −53% | −20% |

Since ASICs arrived in 2013, difficulty has never been lower 105,000 blocks (about two years) later; the smallest gain was 1.33×. Work per coin is the market's memory of price, written in sunk hardware. That is the sense in which it acts as a floor: not a wall under the price, but a cost the network rarely gives back. It is also the work an attacker would have to outspend to rewrite the chain.

## Two lines: a ratchet floor and a trend

The obvious approach is Fred Krueger's "Power Law of Lows": take the lowest value in each chunk of blocks and draw one straight line on a log-log chart. Krueger used 50,000-block chunks; PlanC used 105,000-block half epochs. In work, the chunk size barely matters: every window from 2,016 to 210,000 blocks gives a slope of 12.2–12.5. But the slope does depend on where you start (11.9 from 2010, 8.4 from 2020). In walk-forward tests (fit up to a block, check the next four years), every such line (and its quantile-regression cousins) was breached by 80–96% of later blocks and overshot the next low by six to eight times.

The reason is that one line mixes two different forces:

- **Work per block** is set by the market, and its growth is slowing. Within each halving era, difficulty's log-log slope went 9.7, 17.7, 11.8, 5.8, and 3.6 since 2024.
- **Bitcoin per block** is set by the protocol. It halves every 210,000 blocks, which is exponential in block height, and no power law can fit an exponential.

So I'd separate them and propose two lines.

**The ratchet floor.** Take the lowest work per block of the previous 105,000 blocks, hold it flat, and divide by the scheduled reward plus recent fees. Nothing is fitted; the only choice is the two-year lookback (with one year, it would have been breached briefly in 2021). I back-tested it from every ASIC-era difficulty period as a starting point (328 starts for the next two years, 275 for the next four). Work per bitcoin never closed below it. The closest call was 1.5× above it, just after the China ban. The starts overlap, so this is closer to seven independent two-year tests than 328. Today the ratchet floor is about **147 ZH**, and we're only 1.3–1.4× above it, the thinnest margin since ASICs arrived. It doubles at the next halving, to about 292 ZH at block 1,050,000 in 2028.

**The trend.** Fit the difficulty trend over the last 420,000 blocks: two full halving cycles, all of it the mature ASIC market (slope 5.85). Set it at its 5th percentile and divide by the reward. It sits at about **185 ZH** today. Out of sample it missed the next lows by about 2× on average, against six to eight times for the single lines. But later blocks fell below it 46% of the time, so it's a trend, not a floor.

![How robust is the curve?](robustness.png)

Here's the proposal in one sentence: **publish both rules, recompute them from block headers every 2,016 blocks, and keep score.** If work per bitcoin closes a difficulty period below the ratchet floor, the claim that work ratchets is wrong. With today's margin, that's a live test.

## Dollars are a translation

The identity invites a check. I estimated what one zettahash has cost in dollars since 2010: electricity, hardware and overhead, with the full build in the appendix. It fell roughly 70,000-fold. Over the same 105,000-block windows, the lows of work per bitcoin rise with a slope of about 12.2, and dollar price lows with a slope of about 5.5, matching PlanC. The falling dollar cost of a hash accounts for about 70–80% of that gap. The rest is margin: early miners earned many times their costs, and since 2015 every half-epoch price low has landed between the fleet's electricity-only cost and its estimated all-in cost. That's what a soft floor looks like in dollars. Treat it as consistent with the thesis, not proof of it: some of the inputs are themselves shaped by price.

![Work times dollars per zettahash vs. the price lows](appendix_cost_vs_price.png)

This doesn't dismiss the price power law; it decomposes it. Giovanni Santostasi's theory ties hashrate to price squared, which implies a difficulty slope near 11 if price follows about 5.5. The full-history difficulty slope is 10.9, consistent with that. The slopes within the last two halving eras, 5.8 and 3.6, are well below it. Either that's a temporary deviation or the link is loosening. Pricing in work makes the question testable.

## Energy and policy

At an estimated 19 joules per terahash, a bitcoin takes roughly **1 gigawatt-hour** today. Miners are a buyer of last resort for *interruptible and stranded* power: flared gas, curtailed wind and solar, stranded hydro, landfill methane. They can switch off when the grid needs it. In August 2023 Riot curtailed its Texas mining during a heat wave and earned about $31.7 million in power sales and demand-response credits. For firm power, AI data centers increasingly outbid them.

Policy works the same way. Tax and energy credits, demand-response payments, state utilities selling surplus hydro to miners in Bhutan, Ethiopia and Paraguay, and incentives to capture flare gas don't change the hashes in a block. They lower the marginal miner's cost per joule, so on the chain they look like cheaper energy and pull work in. But policy can be revoked: Paraguay's utility has set its special mining contracts to end in 2027. A floor resting on policy-cheapened energy is softer than one resting on physically cheap energy.

## Looking ahead

These are scenarios, not forecasts, and they assume fees stay near recent levels. Five more halvings by about 2046 lift the ratchet floor roughly 25-fold even if difficulty only holds its two-year low.

- **Difficulty holds its recent low:** about 3,700 ZH by 2046.
- **Growth keeps slowing** at the latest era's rate: about 76,000 ZH.
- **The eight-year trend continues:** about 3,200 ZH by 2032 and 350,000 ZH by 2046, which would need about 67× today's hashing.

One caution: rising work per bitcoin is not rising security. If fees don't replace the subsidy, work per *block* can stall while work per *bitcoin* still climbs.

## What could break this

- **Hashing stops growing.** The ratchet only holds if difficulty rarely gives back two years of gains, and the margin is the thinnest it has been.
- **Fees never replace the subsidy.** They are about 0.6% of miner revenue today.
- **Policy reverses.** After China's 2021 ban, difficulty fell a record 28% at block 689,472.
- **AI and chip supply** compete for miners' power, capital and wafers.
- **I chose the trend's window after seeing results.** The ratchet has a single parameter, but there are only about seven independent tests behind it.
- **Energy and dollar figures are estimates** and partly circular. Only the work is measured.

## Why I think this matters

Dollar charts of bitcoin mix two stories: what a coin costs to make and what dollars are worth. Pricing in work strips out the second. What's left is a market that re-auctions the cost of a coin every two weeks, a protocol that halves the supply every four years, and miners hunting for the cheapest joule. The dollar price is a translation, energy is the base, and hashes are how the protocol counts it.

If bitcoin's cost is anchored in energy, the natural next step is to flip it and price energy itself in sats. That's a post for another day.

I'd love to see others test this, break it, and improve it.

*This is a research proposal for discussion, not investment advice. Projections, energy and dollar figures are estimates.*

## Appendix: translating work into dollars

This appendix builds the dollar cost of one zettahash behind the chart above. It's three pieces, all estimates:

- **Electricity:** the fleet's joules per hash by era (CPUs, GPUs, FPGAs, then ASIC generations from spec sheets; Cambridge fleet averages after 2018), at 3–7¢ per kWh.
- **Hardware:** dollars per terahash from launch prices and the Hashrate Index ASIC price index, weighted by when the running fleet was bought and spread over a two- to three-year life.
- **Everything else:** labor, sites, interest and overhead, scaled from public miners' all-in costs as compiled by CoinShares for 2024–25, about 1.4× electricity plus hardware. There are no usable filings before 2021, so that part is modeled, not measured.

![What a zettahash costs in dollars](appendix_dollars_per_zh.png)

**Findings:**

- **Cost per zettahash:** about $58 million all-in in mid-2010 and about $800 today, with electricity alone at $160–370.
- **The slope gap:** dollars per zettahash fall with a log-log slope of about −5.5 all-in and −4.6 for electricity alone. Against the 6.7-point gap between the work and price slopes, that is 82% all-in, 76% measured at the price-low dates, and 69% for electricity alone. This is an accounting decomposition of an identity, not an independent test.
- **Margin:** in 2011–12, price lows sat 5–13× above the modeled all-in cost; since 2015, at 0.4–0.9× of it.
- **Price lows vs. electricity:** since 2015, every half-epoch low has been 1.7–5.1× above the electricity-only cost at 3¢.
- **Today:** electricity-only cost is about $31,000–73,000 per bitcoin, modeled all-in about $157,000, and the price about $60,500 (27 Nov 2026).

**Circularity:**

- ASIC prices track hashprice, which tracks bitcoin's price.
- Cambridge's fleet mix comes from a dollar profitability test, which may explain why recent price lows sit so consistently near twice the electricity-only cost.
- Public miners' all-in costs include depreciation and stock compensation priced off bitcoin, and AI build-outs now inflate them. Public miners aren't the marginal miner either.

Treat this layer as a translation with error bars of 2× or more, which is why the floor itself stays in work.

---

## Method

- **Data.** Every block header from block 0 to 978,074 (29 Nov 2026), from mempool.space. For each block: expected work, 2^256 ÷ (target + 1) (about difficulty × 2³²); subsidy, 50 ÷ 2^⌊height/210,000⌋; and actual fees.
  - Work is computed exactly from each header's target and summed (the same quantity as Bitcoin's chainwork), not estimated from block times or hashrate.
  - It is *expected* work. The hashes actually tried per block are roughly exponentially distributed, so the relative error over n blocks is about 1/√n, about 2.2% for a 2,016-block period.
- **Work per bitcoin earned.** Total work ÷ (subsidy + fees), per 2,016-block difficulty period, split at halvings.
  - Blocks before 32,256 are excluded, because difficulty was pinned at its minimum.
  - Block height is the regressor; after 2010 it is close to linear in time.
- **Ratchet floor.** At each difficulty period c: the minimum work per block over the prior 105,000 blocks, held flat, ÷ (scheduled subsidy + average fee per block over those 105,000 blocks).
  - Back-tested from every period from block 218,000 on, over the next 105,000 blocks (328 starts) and 210,000 blocks (275 starts). No breaches; minimum margin 0.19 in log10 terms at block 693,504.
  - Margin today 0.12–0.15, the lowest in that history. With a 52,500-block lookback: 6 of 328 starts breached briefly, worst by 0.02, around the 2021 China ban.
- **Trend.** OLS of log10(work per block) on log10(height) over blocks 558,075–978,074: slope 5.85 (HAC standard error 0.24). Shifted to the 5th-percentile residual, ÷ (scheduled subsidy + today's average fee per block).
- **Comparisons.** Lows per window (2,016 to 210,000 blocks), every-period OLS, 1% and 5% quantile regressions, a linear-programming lower envelope, and quadratic, piecewise and exponential forms (39 variants in all).
  - Walk-forward cuts at blocks 315k–840k, with horizons of 105k and 210k blocks. The chart reports cuts at 525k–840k, the mature ASIC market.
- **Drawdowns.** Peak-to-trough decline in daily average price (blockchain.info) and in work per block within each cycle.
- **Energy (estimated).** Joules per hash from hardware spec sheets before 2018 and Cambridge (CBECI) fleet averages after, about 19 J/TH today. The Landauer comparison assumes kT·ln2 at 300 K times about 3×10⁵ bit erasures per double-SHA-256 hash.
- **Event heights.** Exact where an event is a block (97,834; 210,000; 420,000; 630,000; 689,472; 840,000). Otherwise the date is mapped to height from block timestamps.

## References

**Origins of proof-of-work**

- Dwork, C., Naor, M. (1993). Pricing via processing or combatting junk mail. *Advances in Cryptology — CRYPTO '92*, LNCS 740. [doi:10.1007/3-540-48071-4_10](https://doi.org/10.1007/3-540-48071-4_10)
- Jakobsson, M., Juels, A. (1999). Proofs of work and bread pudding protocols. *Secure Information Networks*. [doi:10.1007/978-0-387-35568-9_18](https://doi.org/10.1007/978-0-387-35568-9_18)
- Nakamoto, S. (2008). [Bitcoin: A peer-to-peer electronic cash system](https://bitcoin.org/bitcoin.pdf)

**Cost of production and price**

- Hayes, A. S. (2017). Cryptocurrency value formation: an empirical study leading to a cost of production model for valuing bitcoin. *Telematics and Informatics*. [doi:10.1016/j.tele.2016.05.005](https://doi.org/10.1016/j.tele.2016.05.005)
- Hayes, A. S. (2018). Bitcoin price and its marginal cost of production: support for a fundamental value. *Applied Economics Letters*. [doi:10.1080/13504851.2018.1488040](https://doi.org/10.1080/13504851.2018.1488040) ([arXiv:1805.07610](https://arxiv.org/abs/1805.07610))
- Kristoufek, L. (2020). Bitcoin and its mining on the equilibrium path. *Energy Economics*, 104588. [doi:10.1016/j.eneco.2019.104588](https://doi.org/10.1016/j.eneco.2019.104588)
- Fantazzini, D., Kolodin, N. (2020). Does the hashrate affect the bitcoin price? *Journal of Risk and Financial Management* 13(11), 263. [doi:10.3390/jrfm13110263](https://doi.org/10.3390/jrfm13110263)

**Commodities**

- World Gold Council (2013, updated 2018). [Guidance note on non-GAAP metrics: all-in sustaining costs and all-in costs](https://www.gold.org/goldhub/research/non-gaap-metrics-guide)
- U.S. Energy Information Administration (2020). [Low liquidity and limited available storage pushed WTI crude oil futures prices below zero](https://www.eia.gov/todayinenergy/detail.php?id=43495)

**Power laws**

- Santostasi, G. (2024). [The Bitcoin Power Law Theory](https://giovannisantostasi.medium.com/the-bitcoin-power-law-theory-962dfaf99ee9)
- PlanC (2026). [Recreation of the Power Law of Lows with 105,000-block half epochs](https://x.com/therealplanc/status/2126989746366738486)

**Energy**

- Cambridge Centre for Alternative Finance. [CBECI methodology](https://ccaf.io/cbnsi/cbeci/methodology)
- Carter, N. (2021). [How much energy does Bitcoin actually consume?](https://hbr.org/2021/05/how-much-energy-does-bitcoin-actually-consume) *Harvard Business Review*
- Rudd, Jones, Sechrest, Batten (2024). An integrated landfill gas-to-energy and Bitcoin mining framework. *Journal of Cleaner Production*. [doi:10.1016/j.jclepro.2024.143516](https://doi.org/10.1016/j.jclepro.2024.143516)
- Ethiopian Monitor (23 Feb 2024). [EEP begins selling electric power to data miners in foreign currency](https://ethiopianmonitor.com/2024/02/23/eep-begins-selling-electric-power-to-data-miners-in-foreign-currency/)
- Bitdeer (2025). [September 2025 production and operations update (Form 6-K)](https://ir.bitdeer.com/static-files/f846f3df-3069-4ecb-bebd-876374523ec0): hydro-powered sites at Gedu and Jigmeling, Bhutan, developed with Druk Holding and Investments
- ANDE. [Grupo de Consumo Intensivo Especial, tariff annex](https://www.ande.gov.py/docs/tarifas/11%20RP47191%20ANEXO%20Grupo%20de%20Consumo%20Intensivo%20Especial.pdf): special mining supply contracts may not run past 31 Dec 2027
- Riot Platforms (2023). [August 2023 production and operations update](https://www.riotplatforms.com/riot-announces-august-2023-production-and-operations-updates/)
- Landauer, R. (1961). Irreversibility and heat generation in the computing process. *IBM Journal of Research and Development*. [doi:10.1147/rd.53.0183](https://doi.org/10.1147/rd.53.0183)

**Appendix: dollar inputs**

- Bitcoin Wiki. [Mining hardware comparison](https://en.bitcoin.it/wiki/Mining_hardware_comparison) and [Non-specialized hardware comparison](https://en.bitcoin.it/wiki/Non-specialized_hardware_comparison): CPU, GPU, FPGA and early ASIC hash rates and prices
- CriptoNoticias (1 Jun 2016). [Antminer S9 launch, about $2,100 for 14 TH/s](https://www.criptonoticias.com/mineria/bitmain-anuncia-lanzamiento-nuevo-minero-antminer-s9/)
- MinerUpdate. [Antminer S9 drops 91% in value](https://www.minerupdate.com/news/trending-news/antminer-s9-drops-91-in-value-in-a-little-over-a-year): secondhand under $200 by December 2018
- ForkLog (Apr 2019). [Antminer S17 series goes on sale](https://forklog.com/en/bitmains-new-antminer-17-series-bitcoin-miners-go-on-sale/): S17 Pro 53 TH/s at $2,366
- Cointelegraph (23 Mar 2020). [Bitmain S19 Antminers sell out](https://cointelegraph.com/news/bitmain-s19-antminers-sell-out-wont-ship-until-may-11): S19 Pro about $2,920
- The Block (17 Dec 2020). [The bidding war for bitcoin mining hardware is heating up](https://www.theblock.co/news/ecosystems/2020-12-17-bitcoin-mining-hardware-bidding-war-88151)
- Cointelegraph (Dec 2022). [Bitcoin ASIC miner prices hovering at lows not seen in years](https://cointelegraph.com/news/bitcoin-asic-miner-prices-hovering-at-lows-not-seen-in-years): Hashrate Index, $119.25/TH peak (May 2021) to $15.71/TH
- Hashrate Index. [What is the Antminer S21?](https://hashrateindex.com/blog/what-is-the-antminer-s21-everything-to-know-about-bitmains-latest-asic-miner/): $14–19.6/TH at launch
- Bull Miners (2026). [Upcoming ASIC miners 2026–2027](https://bullminers.eu/upcoming-asic-miners-2026-2027/): Hashrate Index sub-14 J/TH band, $21.15–18.38/TH
- CoinShares. [2024 Mining Report](https://coinshares.com/insights/research-data/2024-mining-report/), [Bitcoin Mining Report Q3 2024](https://coinshares.com/insights/research-data/bitcoin-mining-report-q3-2024/), [Q4 2025](https://researchblog.coinshares.com/coinshares-bitcoin-mining-report-q4-2025-6ec054d71554), [Q1 2026](https://coinshares.com/insights/research-data/bitcoin-mining-report-q1-2026/): listed-miner cash and all-in cost per bitcoin
- Riot Platforms. [Full-year 2022 results](https://www.riotplatforms.com/riot-reports-full-year-2022-financial-results-current-operational-and-financial-highlights/) and [full-year 2024 results](https://www.riotplatforms.com/riot-platforms-reports-full-year-2024-financial-results-current-operational-and-financial-highlights/): cost to mine per bitcoin

**Events on the chart**

- 1: Hanyecz, L. (10 May 2010). [Generating Bitcoins with your video card](https://bitcointalk.org/index.php?topic=133.0)
- 2: First pool-mined block, 97,834 (16 Dec 2010): [Bitcoin Wiki, 2010](https://en.bitcoin.it/wiki/2010)
- 3: Open-source FPGA miner (20 May 2011): [BitcoinWiki](https://bitcoinwiki.org/wiki/Open_Source_FPGA_Bitcoin_Miner)
- 5: [Working Avalon ASIC confirmed](https://bitcoinmagazine.com/business/working-avalon-asic-confirmed-1359613230), *Bitcoin Magazine*, 31 Jan 2013
- 6: [Bitmain's Antminer S9 ready to order](https://bitcointalk.org/index.php?topic=1493601.0), 2016
- 8: [Bitcoin's average transaction fee only surpassed $55 once](https://www.theblock.co/news/ecosystems/2018-10-14-bitcoin-median-transaction-fee-has-been-less-than-0-3-for-more-than-3-months-1721), *The Block*
- 10: [China vows to crack down on bitcoin mining](https://www.reuters.com/technology/china-says-it-will-crack-down-bitcoin-mining-trading-activities-2021-05-21/), Reuters, 21 May 2021; [difficulty drops after China hashrate collapse](https://www.cnbc.com/2021/07/03/bitcoin-mining-difficulty-drops-after-hashrate-collapse-in-china-.html), CNBC, 3 Jul 2021
- 11: [Core Scientific files for bankruptcy](https://www.reuters.com/technology/bitcoin-miner-core-scientific-file-chapter-11-bankruptcy-cnbc-2022-12-21/), Reuters, 21 Dec 2022
- 12: Rodarmor, C. [Inscribing mainnet](https://rodarmor.com/blog/inscribing-mainnet/)
- 13: [The Bitcoin halving is here, and with it a giant surge in transaction fees](https://www.coindesk.com/tech/2024/04/20/bitcoin-blockchain-has-fourth-halving-in-15-year-history-in-show-of-monetary-policy-set-by-code), CoinDesk, 20 Apr 2024
- 14: [Core Scientific to provide ~200 MW of infrastructure to host CoreWeave's HPC services](https://investors.corescientific.com/news-events/press-releases/detail/74/core-scientific-to-provide-approximately-200-mw-of-infrastructure-to-host-coreweaves-high-performance-computing-services-capturing-significant-ai-compute-opportunity), 3 Jun 2024
