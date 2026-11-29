# Appendix sources and assumptions (dollar layer)

All dollar figures are ESTIMATES. The main floor fit uses no dollars.

## Hardware price anchors ($/TH)

| Date | $/TH | What | Source |
|---|---|---|---|
| 2009-06-01 | 2.5e+07 | CPU (Core 2 Quad, ~0.02-0.06 MH/s per $) | Bitcoin Wiki non-specialized hardware |
| 2010-09-01 | 5e+05 | GPU (Radeon HD 5870, ~1.65-2.34 MH/s per $) | Bitcoin Wiki non-specialized hardware |
| 2011-12-01 | 1e+06 | GPU HD 6990 (~0.9-1.1) / FPGA Icarus, ModMiner, X6500 (~0.66-0.75 MH/s per $) | Bitcoin Wiki |
| 2013-02-01 | 1.959e+04 | Avalon Batch 1, 66.3 GH/s, $1,299 | Bitcoin Wiki mining hardware comparison |
| 2014-12-01 | 320.3 | Antminer S5, 1.155 TH/s, $370 | Bitcoin Wiki mining hardware comparison |
| 2015-09-01 | 375.1 | Antminer S7, 4.86 TH/s, $1,823 | Bitcoin Wiki mining hardware comparison |
| 2016-06-01 | 150 | Antminer S9 launch, 14 TH/s, $2,100 | CriptoNoticias 1 Jun 2016 |
| 2018-12-01 | 14.81 | S9 secondhand < $200 (resale) | MinerUpdate |
| 2019-04-01 | 44.64 | Antminer S17 Pro launch, 53 TH/s, $2,366 | ForkLog Apr 2019 |
| 2020-03-23 | 26.55 | S19 Pro launch, 110 TH/s, ~$2,920 | Cointelegraph 23 Mar 2020 |
| 2020-11-15 | 28 | Luxor rig index, top tier $28/TH | The Block 17 Dec 2020 |
| 2020-12-17 | 35 | Luxor rig index $35/TH | The Block 17 Dec 2020 |
| 2021-05-07 | 119.2 | Hashrate Index <38 J/TH peak | Cointelegraph (Hashrate Index) |
| 2022-12-25 | 15.71 | Hashrate Index <38 J/TH | Cointelegraph (Hashrate Index) |
| 2023-10-01 | 17 | S21 launch $14-19.6/TH | Hashrate Index blog |
| 2026-01-01 | 30 | S23 Hyd listed ~$30/TH | Bull Miners (citing Bitmain) |
| 2026-03-16 | 21.15 | Hashrate Index <14 J/TH band launch | Bull Miners (citing Hashrate Index) |
| 2026-09-01 | 18.38 | Hashrate Index <14 J/TH | Bull Miners (citing Hashrate Index) |

Pre-2013 values come from Bitcoin Wiki tables of Mhash/s per $. Those prices are not always launch prices, and some ASIC rows show later, discounted prices. The 2018 S9 value is a resale price. The 2026 index values come from Bull Miners, which cites Hashrate Index; the live index page needs JavaScript and could not be read directly.

## Filings: cost per BTC converted to $/ZH

| Period | Series | $/BTC | ZH/BTC (network) | $/ZH | Source |
|---|---|---|---|---|---|
| 2021-01-01 to 2021-12-31 | Riot cost to mine ex-depreciation (2021 method) | 11,939 | 13.0 | 920 | Riot FY2022 release |
| 2022-01-01 to 2022-12-31 | Riot cost to mine ex-miner depreciation | 8,461 | 20.4 | 414 | Riot FY2024 release |
| 2023-01-01 to 2023-12-31 | Riot cost to mine ex-miner depreciation | 3,831 | 33.5 | 114 | Riot FY2024 release |
| 2024-01-01 to 2024-12-31 | Riot cost to mine ex-miner depreciation | 32,216 | 86.8 | 371 | Riot FY2024 release |
| 2022-01-01 to 2022-12-31 | Riot incl. miner depreciation | 24,561 | 20.4 | 1,202 | Riot FY2024 release |
| 2023-01-01 to 2023-12-31 | Riot incl. miner depreciation | 36,521 | 33.5 | 1,090 | Riot FY2024 release |
| 2024-01-01 to 2024-12-31 | Riot incl. miner depreciation | 64,421 | 86.8 | 742 | Riot FY2024 release |
| 2023-07-01 to 2023-09-30 | CoinShares listed-miner cash cost | 25,000 | 36.0 | 695 | CoinShares 2024 Mining Report |
| 2024-01-01 to 2024-03-31 | CoinShares listed-miner cash cost | 47,200 | 49.9 | 947 | CoinShares (via LinkedIn summary, Nov 2024) |
| 2024-04-01 to 2024-06-30 | CoinShares listed-miner cash cost | 49,500 | 83.3 | 594 | CoinShares Q3 2024 report |
| 2024-07-01 to 2024-09-30 | CoinShares listed-miner cash cost | 55,950 | 116.7 | 479 | CoinShares Q3 2024 report |
| 2025-04-01 to 2025-06-30 | CoinShares listed-miner cash cost | 74,600 | 167.1 | 446 | CoinShares Q4 2025 report |
| 2025-10-01 to 2025-12-31 | CoinShares listed-miner cash cost | 79,995 | 205.5 | 389 | CoinShares Q1 2026 report |
| 2024-04-01 to 2024-06-30 | CoinShares listed-miner all-in | 96,100 | 83.3 | 1,153 | CoinShares (via LinkedIn summary, Nov 2024) |
| 2024-07-01 to 2024-09-30 | CoinShares listed-miner all-in | 106,000 | 116.7 | 908 | CoinShares Q3 2024 report |
| 2025-04-01 to 2025-06-30 | CoinShares listed-miner all-in | 137,800 | 167.1 | 825 | CoinShares Q4 2025 report |

## Model

- **Electricity:** $/ZH = fleet J/TH × 10⁹ ÷ 3.6×10⁶ × $/kWh, with a band of 3–7¢ and a central value of 5¢. Fleet J/TH is 2× the frontier spec before 2018 and CBECI fleet averages after (taken from a secondary table and partly price-informed).
- **Hardware:** for each difficulty period, the average $/TH of the machines running is weighted by purchase timing. Purchases are fleet growth plus replacement of H/L per unit time, over the trailing L years. That cost is divided by the hashes one TH/s does in L years, with L = 2 (high) to 3 (low).
- **Other costs:** a multiplier k = 1.42, the median ratio of CoinShares weighted-average all-in $/ZH (Q2 2024, Q3 2024, Q2 2025) to central electricity plus hardware. Upper edge = (7¢ electricity + 2-year hardware) × k. The curve before 2021 is modeled, not measured.
- **Riot caveat:** Riot's cost to mine is net of power and demand-response credits, so 2023 ($3,831 per BTC) is exceptionally low. Its 2021 figure uses the older method.
- **CoinShares caveats:** the Q1 2024 cash cost and the Q2 2024 all-in cost come from a CoinShares authors' LinkedIn summary. The Q3 2023 report gives $16,800 (production) and $25,000 (cash); $25,000 is used.

## Key results

- **Slopes over 105k-block half epochs from block 105,000:** work lows 12.17, price lows 5.51, gap 6.66.
- **$/ZH slope, all segments from 105k:** all-in central -5.49 (82% of the gap); electricity -4.63 (69%); hardware -5.91. Measured at the price-low dates: -5.11 (76%).
- **The rest is margin compression:** price low ÷ modeled all-in fell from 13.2 (2011) and 5.2 (2012) to 0.36–0.87 (2015–2026). Price low ÷ electricity-only (3¢) has been 1.7–5.1 since 2015.
- **Today (2026-11-28):** work 198 ZH/BTC; electricity $158–369/ZH ($31,331–73,106/BTC); modeled all-in central $792/ZH ($156,718/BTC); upper $1054/ZH ($208,535/BTC); price $60,501 (2026-11-27).

## Circularity

- ASIC $/TH tracks hashprice, which tracks the BTC price (2022: −87%).
- CBECI's fleet mix uses a profitability test, so it is partly price-based.
- Public-miner D&A and stock compensation are set in BTC-priced markets, and AI/HPC build-outs inflate the all-in figures from 2025 on (CoinShares says so).
- Public miners are not the marginal miner.
- Electricity at a fixed ¢/kWh band is the least circular piece.

## Files

- appendix.py and appendix_charts.py (code)
- appendix_dollars_per_zh.csv (per difficulty period)
- appendix_filings.csv
- appendix_results.json
