#!/usr/bin/env bash
# Rebuild everything from block headers. Step 1 is slow (~65k API calls); skip it if data/blocks.jsonl exists.
set -euo pipefail
cd "$(dirname "$0")"
TIP=${TIP:-978074}
PY=${PY:-python3}
[ -f data/blocks.jsonl ] || $PY analysis/fetch_headers.py "$TIP" 6   # 1. headers from mempool.space -> data/blocks.jsonl
$PY analysis/build_blocks.py        # 2. per-block work, subsidy, fees -> data/hashwork_blocks.csv (not committed)
$PY analysis/prep.py                # 3. per-difficulty-period table -> data/segments.csv
$PY analysis/analysis.py > results/analysis_out.txt   # 4. fit comparison -> results/fit_comparison.json
$PY analysis/dtest.py               # 5. walk-forward of difficulty-trend forms -> results/difficulty_walkforward.json
$PY analysis/model.py               # 6. trend fit (WLS, HAC SE, 5th pct) -> results/model_results.json
$PY analysis/ratchet_backtest.py    # 7. ratchet floor back-test + drawdowns -> results/ratchet_results.json
$PY analysis/charts.py              # 8. detailed hero + robustness charts -> proposal/
$PY analysis/charts_simple.py       # 8b. simple hero + drawdown charts used in the post -> proposal/
$PY analysis/appendix.py            # 9. dollars-per-ZH cost model -> results/appendix_*.{json,csv}
$PY analysis/appendix_charts.py     # 10. appendix charts -> proposal/
$PY proposal/render.py              # 11. proposal/post.html (PDF: print post.html with headless Chrome)
