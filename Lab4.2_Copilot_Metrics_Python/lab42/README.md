# Lab 4.2 · Pull and analyse Copilot metrics with Python

Turn raw Copilot metrics into an adoption summary. The lab uses the live org report if you have
access, otherwise the provided synthetic NDJSON, which has planted defects.

## Files
| File | Purpose |
|---|---|
| `make_synthetic.py` | Creates `data/copilot_users_28day_synthetic.ndjson` (40 seats, 2–29 Nov 2026, planted defects) and `data/seats.csv` |
| `fetch_metrics.py` | **Step 1** – pulls the live GitHub report + seat list, or copies the synthetic file |
| `analyse_metrics.py` | **Step 2** – data-quality checks → cleaning → adoption summary, CSVs and 2 charts in `output/` |

## Setup (once)
```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1          # macOS/Linux: source .venv/bin/activate
pip install pandas matplotlib requests
```

## Run – synthetic (always works)
```powershell
python make_synthetic.py            # only if data/ is empty
python fetch_metrics.py --synthetic
python analyse_metrics.py
```

## Run – live org
```powershell
$env:GITHUB_TOKEN = "<token with Copilot metrics: read on the org>"
python fetch_metrics.py --org <ORG_NAME>
python analyse_metrics.py
```
Prerequisites: the org's Copilot usage metrics policy is set to **Enabled**, the token has **Copilot metrics: read**
(classic PAT: `manage_billing:copilot` or `read:org`), and some Copilot usage exists. A new training org has
little or no data, so use synthetic mode. If live field names differ from the training schema,
add them to `FIELD_MAP` in `analyse_metrics.py`.

## Planted defects (trainer answer key)
| # | Defect | Rows | What the script does |
|---|---|---|---|
| D1 | Exact duplicate rows (re-download) | 8 | Dropped |
| D2 | Same user with two login spellings (`Dev05-Lumen`) | 6 | Lower-cased |
| D3 | Acceptances greater than suggestions | 3 | Capped |
| D4 | Negative count | 1 | Dropped |
| D5 | Numbers stored as text | 5 | Converted |
| D6 | Missing `user_login` | 1 | Dropped |
| D7 | Future day / bad date format | 1 + 1 | Dropped |
| D8 | Truncated JSON line | 1 | Skipped |

## Expected result (synthetic)
Raw 426 lines → 413 clean rows · 40 seats · **34 active (85%)** · weekly active users **21 → 26 → 32 → 34** ·
**6 never-used seats** · acceptance rate **29.4%** · regular use of each feature: chat 59% of active days, agent 16%, CLI 9%.
