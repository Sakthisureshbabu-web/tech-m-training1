"""Copilot cost & ROI model - pure Python, no dependencies.

ROI = (hours saved x loaded hourly cost - total Copilot cost) / total Copilot cost
"""
import json

REQUIRED = [
    "months", "seats", "active_share", "seat_price_per_month", "included_credits_per_seat_month",
    "credits_used_per_active_user_month", "price_per_extra_credit", "agent_actions_cost_per_month",
    "tooling_cost_per_month", "enablement_one_time", "admin_hours_per_month", "hours_saved_per_week",
    "working_weeks_per_year", "loaded_hourly_cost", "share_of_saved_time_counted",
    "hours_low", "hours_high", "active_low", "active_high",
]


def load_inputs(path):
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    missing = [k for k in REQUIRED if data.get(k) is None]
    if missing:
        raise ValueError("Fill these inputs first: " + ", ".join(missing))
    for k in ("active_share", "share_of_saved_time_counted", "active_low", "active_high"):
        if not 0 <= data[k] <= 1:
            raise ValueError(f"{k} must be a fraction between 0 and 1 (e.g. 0.8 for 80%)")
    return data


def compute(i, hours=None, active=None):
    """Return every cost and value line. hours/active override the base case (used for sensitivity)."""
    hours = i["hours_saved_per_week"] if hours is None else hours
    active = i["active_share"] if active is None else active
    m = i["months"]
    active_users = i["seats"] * active

    seat_cost = i["seats"] * i["seat_price_per_month"] * m
    credits_used = active_users * i["credits_used_per_active_user_month"] * m
    credits_included = i["seats"] * i["included_credits_per_seat_month"] * m
    overage_credits = max(0.0, credits_used - credits_included)
    overage_cost = overage_credits * i["price_per_extra_credit"]
    agent_cost = i["agent_actions_cost_per_month"] * m
    tooling_cost = i["tooling_cost_per_month"] * m
    enablement = i["enablement_one_time"]
    admin_cost = i["admin_hours_per_month"] * m * i["loaded_hourly_cost"]
    total_cost = seat_cost + overage_cost + agent_cost + tooling_cost + enablement + admin_cost

    hours_counted = active_users * hours * i["working_weeks_per_year"] * m / 12 * i["share_of_saved_time_counted"]
    value = hours_counted * i["loaded_hourly_cost"]
    roi = (value - total_cost) / total_cost if total_cost else 0.0
    per_hour_week = active_users * i["working_weeks_per_year"] * m / 12 * i["share_of_saved_time_counted"] * i["loaded_hourly_cost"]
    break_even = total_cost / per_hour_week if per_hour_week else 0.0

    return {
        "active_users": active_users,
        "cost_lines": {
            "Seats": seat_cost,
            "AI credit overage": overage_cost,
            "Coding agent / Actions": agent_cost,
            "Measurement tooling": tooling_cost,
            "Enablement (one-time)": enablement,
            "Platform owner admin": admin_cost,
        },
        "credits_used": credits_used,
        "credits_included": credits_included,
        "total_cost": total_cost,
        "hours_counted": hours_counted,
        "value": value,
        "net_benefit": value - total_cost,
        "roi": roi,
        "cost_per_active_user_month": total_cost / active_users / m if active_users and m else 0.0,
        "break_even_hours_per_week": break_even,
    }


def sensitivity(i):
    """ROI grid: rows = hours saved per week, columns = active share (low / base / high)."""
    h_lo, h_base, h_hi = i["hours_low"], i["hours_saved_per_week"], i["hours_high"]
    hours_rows = [h_lo, (h_lo + h_base) / 2, h_base, (h_base + h_hi) / 2, h_hi]
    active_cols = [i["active_low"], i["active_share"], i["active_high"]]
    grid = [[compute(i, h, a)["roi"] for a in active_cols] for h in hours_rows]
    return hours_rows, active_cols, grid


def apply_lab42_metrics(i, seats_csv, metrics_csv):
    """Replace seats and active share with real numbers from Lab 4.2 (seats.csv + output/clean_metrics.csv)."""
    import csv
    with open(seats_csv, encoding="utf-8") as f:
        seats = {r["user_login"].strip().lower() for r in csv.DictReader(f) if r.get("user_login")}
    with open(metrics_csv, encoding="utf-8") as f:
        active = {r["user_login"].strip().lower() for r in csv.DictReader(f) if r.get("user_login")}
    if not seats:
        raise ValueError("seats.csv is empty")
    i = dict(i)
    i["seats"] = len(seats)
    i["active_share"] = round(len(active & seats) / len(seats), 3)
    i["_source"] = f"seats and active share from Lab 4.2 ({len(active & seats)} active of {len(seats)} seats)"
    return i
