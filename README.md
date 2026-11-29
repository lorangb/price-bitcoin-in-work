# Price Bitcoin in Work, Not Dollars

> Proposal for discussion; not peer reviewed; **not investment advice**. Numbers are as of block 978,074 (late November 2026).

This repo holds a research proposal and the code behind it. The idea is to measure what a bitcoin costs in the protocol's own unit, **work** (expected hashes, 2^256/(target+1) per block), instead of dollars. It also looks at what that measure can and can't say about the dollar price.

- The write-up is `proposal/post.md`, a short plain-language post (about 1,000 words) with a method appendix. A rendered copy is in `proposal/post.pdf`.
- It has three parts: the measurement (work per bitcoin earned), a **ratchet floor** with no fitted slope, and a **trend** line that guides but isn't a floor.
- An appendix translates work into dollars using electricity and hardware cost bands.

## The model (short version)

| Quantity | Definition | Stats |
|---|---|---|
| Work per bitcoin | Σ(difficulty × 2³²) ÷ (subsidy + fees), per 2,016-block difficulty period | This is measured, not fitted. Expected-work noise is about 2.2% per period. |
| Ratchet floor | Min work per block over the prior 105,000 blocks ÷ (scheduled subsidy + trailing average fee) | No fitted slope. Back-tested from 328 starts (105k horizon) and 275 starts (210k horizon) with 0 breaches, though the starts overlap. Today: 147 ZH per BTC. |
| Trend | log₁₀(hashes/block) = −11.195 + 5.855·log₁₀(h), shifted −0.113, ÷ block reward | Slope ± 0.244 (HAC SE), R² 0.97, n = 211 periods (the last 420k blocks). Later blocks fell below it out of sample 46% of the time. |
| Single power law (comparison only) | log₁₀(ZH/BTC) = −70.07 + 12.17·log₁₀(h), fit through the 105k-block lows | ± 0.75, R² 0.97, n = 9. Overshot later lows by 6–8× out of sample. |

## Reproduce

```bash
pip install -r requirements.txt
./run_all.sh            # PY=python3 by default; TIP=978074 by default
```

`run_all.sh` runs these steps (every script uses repo-relative paths, so you can run it from anywhere):

| Step | Script | Output |
|---|---|---|
| 1 | `analysis/fetch_headers.py <tip>` | `data/blocks.jsonl`: every block header plus fees from mempool.space `/api/v1/blocks/{h}`. About 65k requests; it can resume and is skipped if the file exists. ~215 MB, not committed. |
| 2 | `analysis/build_blocks.py` | `data/hashwork_blocks.csv`: exact per-block work, subsidy, fees and J/TH estimates. ~100 MB, not committed. |
| 3 | `analysis/prep.py` | `data/segments.csv`: one row per difficulty period, split at halvings (committed). |
| 4 | `analysis/analysis.py` | `results/fit_comparison.json`, `results/analysis_out.txt`: comparison of the fitted forms and walk-forward tests |
| 5 | `analysis/dtest.py` | `results/difficulty_walkforward.json` |
| 6 | `analysis/model.py` | `results/model_results.json`: trend fit (WLS, HAC SE, 5th-percentile shift, projections) |
| 7 | `analysis/ratchet_backtest.py` | `results/ratchet_results.json`: ratchet back-test, margins, projections, drawdown table |
| 8 | `analysis/charts.py` | Detailed charts: `proposal/hero_detailed.png` (full event timeline, fits) and `proposal/robustness.png` |
| 8b | `analysis/charts_simple.py` | Charts for the short post: `proposal/hero_powerlaw.png` (lead, log-log), `proposal/drawdowns.png`, plus `proposal/hero.png` (linear-axis version, not used in the post) |
| 9 | `analysis/appendix.py` | `results/appendix_*.json/csv`: dollars-per-ZH cost model (sources in `results/appendix_sources.md`) |
| 10 | `analysis/appendix_charts.py` | `proposal/appendix_*.png` |
| 11 | `proposal/render.py` | `proposal/post.html`. To make the PDF, print it with headless Chrome: `chrome --headless --print-to-pdf=post.pdf post.html` |

If you start from `data/segments.csv`, which is committed, you can skip steps 1–3.

## Data and inputs

- **Block headers and fees** come from [mempool.space](https://mempool.space/docs/api) (public API).
- **USD price** is the blockchain.com market-price series in `data/btc_price_blockchaininfo.json`. It's used only for the drawdown table and the dollar appendix.
- **J/TH anchors** are in `data/anchors.json`, using spec-sheet frontier miners and Cambridge CBECI fleet averages for 2018–2026. These are **estimates**. The model itself uses no energy, USD or calendar inputs.
- **Sources for the dollar appendix** (miner filings, CoinShares, hardware prices) are listed in `results/appendix_sources.md`.

Known caveats are covered in the post's "What could break this" section. Note that `results/work_to_energy.png` is a working chart and isn't used in the post.

## License

No license has been granted yet. © Bart Lorang, all rights reserved.
