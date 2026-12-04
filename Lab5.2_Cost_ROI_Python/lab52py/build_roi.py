"""Lab 5.2 - Build the Copilot cost & ROI model.

  python build_roi.py                                       # practice values (fictional)
  python build_roi.py --inputs inputs/my_inputs.json        # your organisation's values
  python build_roi.py --inputs inputs/my_inputs.json --lab42 ../lab42   # seats + active share from Lab 4.2
  python build_roi.py --what-if hours_saved_per_week=1.0   # quick what-if from the command line

Writes output/Copilot_Cost_ROI_Model.xlsx (live formulas), roi_summary.md and two charts.
"""
import argparse
import json
import os

from roi import charts
from roi.excel import write_workbook
from roi.model import apply_lab42_metrics, compute, load_inputs, sensitivity


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--inputs", default="inputs/practice_inputs.json")
    ap.add_argument("--lab42", help="Lab 4.2 folder containing data/seats.csv and output/clean_metrics.csv")
    ap.add_argument("--what-if", action="append", default=[], metavar="KEY=VALUE")
    ap.add_argument("--out", default="output")
    a = ap.parse_args()

    i = load_inputs(a.inputs)
    if a.lab42:
        i = apply_lab42_metrics(i, os.path.join(a.lab42, "data", "seats.csv"),
                                os.path.join(a.lab42, "output", "clean_metrics.csv"))
        print(i["_source"])
    for kv in a.what_if:
        k, v = kv.split("=", 1)
        if k not in i:
            raise SystemExit(f"Unknown input: {k}")
        i[k] = float(v)
        print(f"What-if: {k} = {v}")

    r = compute(i)
    hours_rows, active_cols, grid = sensitivity(i)
    lo, hi = min(min(row) for row in grid), max(max(row) for row in grid)
    cur = i.get("currency", "")

    print(f"\n=== Copilot cost & ROI ({cur}, {i['months']} months) ===")
    for name, v in r["cost_lines"].items():
        print(f"  {name:<28}{v:>14,.0f}")
    print(f"  {'TOTAL COST':<28}{r['total_cost']:>14,.0f}")
    print(f"  {'Hours saved (counted)':<28}{r['hours_counted']:>14,.0f}")
    print(f"  {'VALUE OF TIME SAVED':<28}{r['value']:>14,.0f}")
    print(f"  {'ROI':<28}{r['roi']:>14.1%}")
    print(f"  {'Cost / active user / month':<28}{r['cost_per_active_user_month']:>14,.0f}")
    print(f"  {'Break-even h/week':<28}{r['break_even_hours_per_week']:>14.2f}")
    print(f"  {'ROI range (sensitivity)':<28}{lo:>8.1%} to {hi:.1%}")

    os.makedirs(a.out, exist_ok=True)
    xlsx = os.path.join(a.out, "Copilot_Cost_ROI_Model.xlsx")
    write_workbook(i, xlsx)
    charts.cost_breakdown(r, cur, os.path.join(a.out, "cost_breakdown.png"))
    charts.sensitivity_heatmap(hours_rows, active_cols, grid, os.path.join(a.out, "roi_sensitivity.png"))

    sentence = (f"If active developers save about {i['hours_saved_per_week']:g} hours a week and we count "
                f"{i['share_of_saved_time_counted']:.0%} of that time, Copilot returns about {r['roi']:.0%} on a yearly "
                f"cost of {r['total_cost']:,.0f} {cur}; it breaks even at {r['break_even_hours_per_week']:.2f} hours a week. "
                f"Across our assumptions the range is {lo:.0%} to {hi:.0%}.")
    with open(os.path.join(a.out, "roi_summary.md"), "w", encoding="utf-8") as f:
        f.write("# Copilot cost & ROI – summary\n\n")
        f.write(f"*Inputs: {a.inputs}" + (f"; {i['_source']}" if "_source" in i else "") + "*\n\n")
        f.write("| Line | Value |\n|---|---|\n")
        for name, v in r["cost_lines"].items():
            f.write(f"| {name} | {v:,.0f} |\n")
        f.write(f"| **Total cost** | **{r['total_cost']:,.0f}** |\n| Value of time saved | {r['value']:,.0f} |\n")
        f.write(f"| **ROI** | **{r['roi']:.1%}** |\n| Break-even hours/week | {r['break_even_hours_per_week']:.2f} |\n\n")
        f.write(f"**Leadership sentence:** {sentence}\n")
    print(f"\n{sentence}\n\nWrote {xlsx}, roi_summary.md, cost_breakdown.png, roi_sensitivity.png in {a.out}/")


if __name__ == "__main__":
    main()
