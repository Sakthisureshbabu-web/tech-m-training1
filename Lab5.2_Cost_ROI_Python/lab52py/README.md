# Lab 5.2 · Build a cost & ROI model (Python)

Builds the Copilot cost & ROI model from an inputs file and writes an **Excel workbook with live formulas**
that the platform owner keeps and updates – plus a summary and two charts.

```
ROI = (hours saved × loaded hourly cost − total Copilot cost) ÷ total Copilot cost
```

## Files
| Path | Purpose |
|---|---|
| `inputs/practice_inputs.json` | Fictional classroom values (not GitHub prices) |
| `inputs/template_inputs.json` | Blank template – copy to `my_inputs.json` and fill every `null` |
| `roi/model.py` | The model: cost lines, value, ROI, break-even, sensitivity, Lab 4.2 link |
| `roi/excel.py` | Writes the Excel model (Inputs, Summary, Model, Sensitivity – all formulas) |
| `roi/charts.py` | Cost breakdown + ROI sensitivity heat-map |
| `build_roi.py` | Command line entry point |
| `tests/test_model.py` | 5 tests (expected practice numbers, guards) |

## Run (VS Code terminal)
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install openpyxl matplotlib pytest

python -m pytest -q                       # 5 passed
python build_roi.py                       # practice values
```
Open `output/Copilot_Cost_ROI_Model.xlsx` in Excel (formulas recalculate on open), `output/roi_summary.md`
(Ctrl+Shift+V) and the two PNG charts.

## Expected (practice values)
Total cost 6,192,000 · value 14,720,000 · **ROI 137.7%** · break-even **0.84 h/week** · range **−4.2% to 423.5%**.

## What-ifs
```powershell
python build_roi.py --what-if credits_used_per_active_user_month=300   # ROI 155.6% (no overage)
python build_roi.py --what-if active_share=0.6                         # ROI 91.7%
python build_roi.py --what-if seat_price_per_month=1800                # ROI 113.0%
python build_roi.py --what-if hours_saved_per_week=1.0                 # ROI 18.9%
python build_roi.py --what-if share_of_saved_time_counted=1.0          # ROI 375.5% (!)
```

## Link to Lab 4.2 (real adoption)
```powershell
python build_roi.py --lab42 ..\lab42      # uses lab42\data\seats.csv + lab42\output\clean_metrics.csv
```
With the Lab 4.2 synthetic data: 40 seats, 34 active → ROI ≈ 4% – fixed costs (tooling, enablement,
admin) dominate a small rollout. That is the discussion point.

## Your real model
```powershell
copy inputs\template_inputs.json inputs\my_inputs.json   # fill all nulls
python build_roi.py --inputs inputs\my_inputs.json
```
