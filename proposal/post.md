---
title: "Price Bitcoin in Work, Not Dollars"
author: Bart Lorang
---

# Price Bitcoin in Work, Not Dollars

**TL;DR.** Every bitcoin block records how much work, meaning hashes, the network spent to produce it. Divide that by the coins the block paid out and you get what a bitcoin costs in the protocol's own unit. Anyone can check it. Measured this way, the cost climbs and rarely gives much back. In every bust, work fell far less than the dollar price. A simple rule, the "ratchet floor," has never been broken since 2013, and today we're closer to it than ever. That makes now a live test. Dollars are a translation: work times the falling dollar cost of a hash. One honest limit: price leads and work follows. The cost is sticky. It doesn't cause the price.

![What a bitcoin costs, in work](hero_powerlaw.png)

On my [Bitcoin page](https://bartlorang.com/bitcoin) I wrote that mining works "much like mining gold, which acts as a kind of price floor." Here is a sharper, testable version of that idea.

## 1. Every block records what a bitcoin costs, in work

To add a block, miners must find a number that clears a target. The target fixes how many hashes (guesses) the network expects to spend. So every block header records its own cost.

Add up that work and divide by the bitcoin miners earned (new coins plus fees). That gives **work per bitcoin**. Today it's about **198 zettahashes** per bitcoin. A zettahash is a billion trillion hashes. At today's estimated fleet efficiency, about 19 joules per terahash, that's roughly 1 gigawatt-hour of electricity (0.8–1.2 GWh), about what 100 US homes use in a year. Hashes stay the measure because they're exact and published in every block. The energy figure depends on an estimate of fleet efficiency, and that keeps falling.

Three things make this a good unit:

- **It's exact and public.** It's computed from the targets themselves, not estimated. Anyone with a node can recompute it.
- **It's re-priced constantly.** Every 2,016 blocks, about two weeks, the network resets the target based on how much hashing showed up. That's a market price for work, written into the chain.
- **It's energy.** You can't make a hash without spending electricity. A hash isn't a fixed amount of energy, because chips keep getting more efficient. But hashes are a ledger of energy spent.

## 2. In work, the cost ratchets up

Dollar charts of bitcoin are violent. Work charts aren't. In every bust, work per block gave back far less than price did.

![In every bust, work gave back far less than price](drawdowns.png)

The reason is sunk cost. Once a machine is bought, it keeps running until the price falls below its power bill, not its full cost. So work holds up when price collapses. Since the first ASIC chips (mining-only hardware) arrived in 2013, work per block has never been lower two years later.

On the log-log chart above, the lows of each 105,000 blocks line up almost on a straight line, a power law. But when I tested that line out of sample, it overshot later lows by 6–8×. So it isn't a floor. A simpler rule works better. I call it the **ratchet floor**: take the lowest work per block of the past two years and divide by the current reward. Nothing is fitted to the data.

- **It has never been breached.** I tested it from every two-week period since 2013. Work per bitcoin never fell below it. Those tests overlap, though. It's closer to seven independent two-year tests.
- **Today is the closest it has ever been.** Work per bitcoin is about 198 ZH. The floor is about 147 ZH. Work is only 1.3–1.4× above it.
- **It steps up at each halving.** When the reward halves in 2028, the floor roughly doubles, to about 292 ZH, even if hashing doesn't grow at all.

So this is a real test that could fail. If work per bitcoin closes a two-week period below the floor, the idea that work ratchets is wrong.

## 3. Dollars are a translation

The dollar price of a bitcoin is roughly the work it takes, times what a unit of work costs in dollars, plus margin.

I estimated what one zettahash has cost in dollars since 2010, counting electricity, hardware and overhead. The cost fell about **70,000-fold**, from about $58 million in 2010 to about $800 today, as chips improved. That falling cost explains roughly three-quarters of the gap between how fast work per bitcoin rises and how fast the dollar price rises. Since 2015, every major price low has landed between miners' electricity-only cost and their estimated all-in cost.

Treat this as consistent with the idea, not proof of it. The dollar inputs are estimates, and some are shaped by price itself. That's why the floor stays in work, where it's measured exactly.

## 4. Price leads, work follows

This is not a claim that work causes the price. Bitcoin's supply can't respond to price. When price falls, the weakest miners shut off, the network lowers the target, and the cost of a coin falls *with* the price. Economists who've studied this find that price moves first and mining follows.

Mining behaves like MIT's beer game: orders placed in a boom arrive after it ends, so hash rate overshoots and then capitulates.

What survives is stickiness. Work is the market's memory of past prices, locked in sunk hardware. It's a level the network rarely gives back, not a wall under the price.

## What I'm proposing

Publish the ratchet floor. Recompute it from block headers every two weeks. Keep score. Alongside it, track the eight-year trend in work (about 185 ZH today) as a guide to where things are heading, but not as a floor. Later blocks have fallen below it almost half the time.

## What could break this

- **Hashing stops growing.** The ratchet holds only while miners keep adding machines, and the margin is the thinnest on record.
- **Fees never replace the new-coin reward.** Fees are under 1% of miner revenue today, and the reward halves every four years.
- **Policy or competition pulls power away.** China's 2021 ban cut work per block by a record 28% in a single adjustment, and AI data centers now bid for the same electricity.

## Why this matters

Dollar charts mix two stories: what a coin costs to make, and what dollars are worth. Pricing in work removes the second. What's left is a market that re-prices a coin's cost every two weeks and a protocol that halves supply every four years, with miners hunting for the cheapest energy. If bitcoin's cost is anchored in energy, the next step is to flip it and price energy in sats. That's a post for another day.

I'd love to see others test this, break it and improve it. The code and data are at [github.com/lorangb/price-bitcoin-in-work](https://github.com/lorangb/price-bitcoin-in-work).

*This is a research proposal for discussion, not investment advice. Projections and dollar figures are estimates.*

---

## Appendix: method and details

**Definitions** (h = block height; 1 ZH = 10²¹ hashes)

- **Work per bitcoin** = Σ(2²⁵⁶ ÷ (target + 1)), about difficulty × 2³² per block, ÷ (subsidy + fees), for each 2,016-block period, split at halvings. This is Bitcoin's chainwork. It's the *expected* hash count, so the noise is about 1/√2016 ≈ 2.2% per period. Blocks before 32,256 are excluded because difficulty sat at its minimum.
- **Ratchet floor** = the minimum work per block over the prior 105,000 blocks, held flat, ÷ (scheduled subsidy + the average fee per block over that window).
- **Trend** = log₁₀(hashes per block) = −11.195 + 5.855 · log₁₀(h), fit with WLS over the last 420,000 blocks and shifted down to its 5th percentile (−0.113), ÷ (subsidy + the recent fee). Slope ± 0.244 (HAC standard error), R² = 0.97, n = 211 periods.

**Tests**

- **Ratchet back-test:** started from every period from block 218,000 on. Over the next 105,000 blocks (328 starts) and 210,000 blocks (275 starts) there were no breaches. The closest margin was 0.19 in log10 terms (1.5×) at block 693,504, after the China ban. With a one-year lookback instead, 6 starts breached briefly, the worst by 0.02.
- **Difficulty two years later:** never lower since 2013 (smallest gain 1.33×).
- **Single power law** through the 105,000-block lows: log₁₀(ZH per bitcoin) = −70.07 + 12.17 · log₁₀(h) (± 0.75, R² = 0.97, n = 9). In walk-forward tests, lines like this, including Krueger- and PlanC-style "power law of lows" and quantile fits, were breached by 80–96% of later blocks and overshot the next low by 6–8×. The trend was breached 46% of the time. The ratchet was never breached.
- **Why one line fails:** work per block is a market quantity whose growth is slowing (era slopes 9.7, 17.7, 11.8, 5.8, 3.6). The reward halves every 210,000 blocks, which is exponential in height, not a power law.

**Drawdowns** (peak to trough within each bust; daily average price from blockchain.info, and work per block)

| Bust | Price | Work per block |
|---|---|---|
| 2011 | −93% | −37% |
| 2013–15 | −85% | −6% |
| 2017–18 | −83% | −32% |
| 2021–22 | −77% | −45% |
| 2025–26 | −53% | −20% |

**Dollar translation** (estimates, error bars of 2× or more)

- **Electricity:** fleet joules per terahash (spec sheets before 2018, Cambridge CBECI fleet averages after; about 19 J/TH today) at 3–7¢ per kWh.
- **Energy per bitcoin** = ZH × J/TH ÷ 3,600, in GWh. Today that's 198 × 19 ÷ 3,600 ≈ 1.04 GWh. The range of 0.8–1.2 GWh uses 15–22 J/TH: a July 2026 machine count by Luxor (≈16) and a bottom-up fleet count (≈21.5), both as reported by bitcoin-powerlaw.com. US homes use EIA's 2022 average of 10,791 kWh per residential customer, which gives about 100 homes (75–110).
- **Hardware:** $/TH, weighted by when the fleet was bought, over a 2–3 year life.
- **Overhead:** about 1.4× electricity plus hardware, from public miners' all-in costs (CoinShares).

The result is about $800 per ZH all-in today, against about $58 million in mid-2010. Dollars per ZH explain 69–82% of the 6.7-point gap between the slope of the work lows (12.2) and the slope of the price lows (5.5). Today the electricity-only cost is about $31,000–73,000 per bitcoin, against a price of about $60,500 (27 Nov 2026). Fees are 0.6% of miner revenue. The inputs are circular: ASIC prices and Cambridge's fleet mix both depend on bitcoin's price.

![Work times dollars per zettahash vs. the price lows](appendix_cost_vs_price.png)

**Projections** (scenarios, with fees held near recent levels): the ratchet floor alone reaches about 292 ZH at block 1,050,000 (2028) and about 3,700 ZH by 2046. The trend gives about 3,200 ZH by 2032.

**Events on the chart:**

| Event | Block | Source |
|---|---|---|
| GPU mining | ≈55,224 | [Hanyecz, 10 May 2010](https://bitcointalk.org/index.php?topic=133.0) |
| First ASIC (Avalon) | ≈218,661 | [Bitcoin Magazine, 31 Jan 2013](https://bitcoinmagazine.com/business/working-avalon-asic-confirmed-1359613230) |
| China mining ban | 689,472 | [Reuters](https://www.reuters.com/technology/china-says-it-will-crack-down-bitcoin-mining-trading-activities-2021-05-21/), [CNBC](https://www.cnbc.com/2021/07/03/bitcoin-mining-difficulty-drops-after-hashrate-collapse-in-china-.html) |
| Halving 4 + Runes fee spike | 840,000 | [CoinDesk, 20 Apr 2024](https://www.coindesk.com/tech/2024/04/20/bitcoin-blockchain-has-fourth-halving-in-15-year-history-in-show-of-monetary-policy-set-by-code) |
| Miners sell power to AI | ≈846,263 | [Core Scientific–CoreWeave, 3 Jun 2024](https://investors.corescientific.com/news-events/press-releases/detail/74/core-scientific-to-provide-approximately-200-mw-of-infrastructure-to-host-coreweaves-high-performance-computing-services-capturing-significant-ai-compute-opportunity) |

**Data and code:** block headers 0–978,074 from mempool.space. The [repo](https://github.com/lorangb/price-bitcoin-in-work) has every script, the result files, the detailed charts (a linear-axis version of the hero chart, the full event timeline, robustness and the dollar build) and the dollar sources.

## References

- Nakamoto, S. (2008). [Bitcoin: A peer-to-peer electronic cash system](https://bitcoin.org/bitcoin.pdf)
- Hayes, A. S. (2017). Cryptocurrency value formation. *Telematics and Informatics*. [doi:10.1016/j.tele.2016.05.005](https://doi.org/10.1016/j.tele.2016.05.005)
- Kristoufek, L. (2020). Bitcoin and its mining on the equilibrium path. *Energy Economics*. [doi:10.1016/j.eneco.2019.104588](https://doi.org/10.1016/j.eneco.2019.104588)
- Fantazzini, D., Kolodin, N. (2020). Does the hashrate affect the bitcoin price? *JRFM* 13(11), 263. [doi:10.3390/jrfm13110263](https://doi.org/10.3390/jrfm13110263)
- Sterman, J. D. (1989). Modeling managerial behavior: misperceptions of feedback in a dynamic decision making experiment. *Management Science* 35(3), 321–339. [doi:10.1287/mnsc.35.3.321](https://doi.org/10.1287/mnsc.35.3.321)
- PlanC (2026). [Power Law of Lows with 105,000-block half epochs](https://x.com/therealplanc/status/2126989746366738486)
- Cambridge Centre for Alternative Finance. [CBECI methodology](https://ccaf.io/cbnsi/cbeci/methodology)
- Bechtold, J. (2026). [Bitcoin hashrate forecast](https://bitcoin-powerlaw.com/en/magazin/hashrate-forecast): CBECI and measured fleet J/TH, 2018–2026
- U.S. EIA. [How much electricity does an American home use?](https://www.eia.gov/tools/faqs/faq.php?id=97&t=3) 10,791 kWh in 2022
- CoinShares. [Bitcoin mining reports, 2024–2026](https://coinshares.com/insights/research-data/2024-mining-report/)
- Full dollar-input sources: `results/appendix_sources.md` in the repo.
