"""Lab 4.2 - Step 2: validate, clean and analyse Copilot metrics -> adoption summary.

Usage:  python analyse_metrics.py                      (reads data/copilot_users_28day.ndjson)
        python analyse_metrics.py --file <path.ndjson> --seats data/seats.csv

Outputs (folder output/):
  data_quality_report.csv   every check, how many rows failed, what we did
  clean_metrics.csv         cleaned user-day records
  weekly_adoption.csv       weekly active users vs seats
  feature_usage.csv         share of active users per feature
  adoption_summary.md       the one-page summary for the platform owner
  weekly_active_users.png, feature_usage.png
"""
import argparse, json, os
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

# Live report field names can differ from the training schema: list candidates, first match wins.
FIELD_MAP = {
    "day": ["day", "date"],
    "user_login": ["user_login", "login", "github_login"],
    "ide": ["ide", "editor"],
    "language": ["language"],
    "used_chat": ["used_chat"],
    "used_agent": ["used_agent"],
    "used_cli": ["used_cli"],
    "code_suggestions": ["code_suggestions", "code_generation_activity_count"],
    "code_acceptances": ["code_acceptances", "code_acceptance_activity_count"],
    "chat_turns": ["chat_turns", "user_initiated_interaction_count"],
}
NUMERIC = ["code_suggestions", "code_acceptances", "chat_turns"]
FLAGS = ["used_chat", "used_agent", "used_cli"]
OUT = "output"


def load_ndjson(path):
    recs, bad = [], 0
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                recs.append(json.loads(line))
            except json.JSONDecodeError:
                bad += 1
    return pd.DataFrame(recs), bad


def normalise(df):
    out = pd.DataFrame(index=df.index)
    for target, candidates in FIELD_MAP.items():
        src = next((c for c in candidates if c in df.columns), None)
        out[target] = df[src] if src else pd.NA
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--file", default="data/copilot_users_28day.ndjson")
    ap.add_argument("--seats", default="data/seats.csv")
    a = ap.parse_args()
    os.makedirs(OUT, exist_ok=True)

    raw, malformed = load_ndjson(a.file)
    df = normalise(raw)
    checks = []
    def log(check, n, action):
        checks.append({"check": check, "rows_affected": int(n), "action": action})
        print(f"  {check:<48}{int(n):>5}   -> {action}")

    print("\n=== DATA QUALITY CHECKS ===")
    log("Malformed JSON lines", malformed, "skipped")
    n0 = len(df)

    miss = df["user_login"].isna() | (df["user_login"].astype(str).str.strip() == "")
    log("Missing user_login", miss.sum(), "dropped")
    df = df[~miss].copy()

    case = df["user_login"] != df["user_login"].str.lower()
    log("Login not lower-case (same user, two spellings)", case.sum(), "lower-cased")
    df["user_login"] = df["user_login"].str.lower().str.strip()

    as_text = df[NUMERIC].apply(lambda s: s.map(lambda v: isinstance(v, str))).any(axis=1)
    log("Numbers stored as text", as_text.sum(), "converted to numbers")
    for c in NUMERIC:
        df[c] = pd.to_numeric(df[c], errors="coerce").fillna(0)

    neg = (df[NUMERIC] < 0).any(axis=1)
    log("Negative counts", neg.sum(), "dropped")
    df = df[~neg]

    over = df["code_acceptances"] > df["code_suggestions"]
    log("Acceptances greater than suggestions", over.sum(), "capped at suggestions")
    df.loc[over, "code_acceptances"] = df.loc[over, "code_suggestions"]

    parsed = pd.to_datetime(df["day"], format="%Y-%m-%d", errors="coerce")
    log("Invalid date format", parsed.isna().sum(), "dropped")
    df = df[parsed.notna()].copy(); df["day"] = parsed[parsed.notna()]
    # report window = 28 days ending on the latest day that has normal volume
    daily = df.groupby("day").size()
    normal = daily[daily >= max(3, daily.median() * 0.2)].index      # ignore stray single rows
    end = normal.max()
    start = max(normal.min(), end - pd.Timedelta(days=27))
    outside = (df["day"] < start) | (df["day"] > end)
    log(f"Day outside report window ({start.date()} to {end.date()})", outside.sum(), "dropped")
    df = df[~outside]

    dup = df.duplicated(subset=["day", "user_login"], keep="first")
    log("Duplicate user-day rows", dup.sum(), "dropped (kept first)")
    df = df[~dup]
    for c in FLAGS:
        df[c] = df[c].fillna(False).astype(bool)

    print(f"\nRows: raw {n0 + malformed} -> clean {len(df)}")
    pd.DataFrame(checks).to_csv(f"{OUT}/data_quality_report.csv", index=False)
    df.to_csv(f"{OUT}/clean_metrics.csv", index=False)

    # ------------------------------------------------------------- adoption analysis
    seats = pd.read_csv(a.seats)["user_login"].str.lower().dropna().unique() if os.path.exists(a.seats) else []
    n_seats = len(seats) or df["user_login"].nunique()
    active = df["user_login"].unique()
    never = sorted(set(seats) - set(active))
    days_active = df.groupby("user_login")["day"].nunique()
    acc_rate = df["code_acceptances"].sum() / max(df["code_suggestions"].sum(), 1)

    df["week"] = df["day"].dt.to_period("W-SUN").apply(lambda p: p.start_time.date())
    weekly = df.groupby("week").agg(active_users=("user_login", "nunique"),
                                    suggestions=("code_suggestions", "sum"),
                                    acceptances=("code_acceptances", "sum")).reset_index()
    weekly["seats"] = n_seats
    weekly["active_share"] = weekly["active_users"] / n_seats
    weekly["acceptance_rate"] = weekly["acceptances"] / weekly["suggestions"].clip(lower=1)
    weekly.to_csv(f"{OUT}/weekly_adoption.csv", index=False)

    per_user = df.groupby("user_login")[FLAGS].any()
    n_days = max(len(df), 1)
    feat = pd.DataFrame({
        "feature": ["Code completions", "Chat", "Agent mode / coding agent", "Copilot CLI"],
        "users": [len(per_user), per_user["used_chat"].sum(), per_user["used_agent"].sum(), per_user["used_cli"].sum()],
        "share_of_active_days": [1.0, df["used_chat"].sum() / n_days, df["used_agent"].sum() / n_days, df["used_cli"].sum() / n_days],
    })
    feat["share_of_active_users"] = feat["users"] / max(len(per_user), 1)
    feat.to_csv(f"{OUT}/feature_usage.csv", index=False)

    by_ide = df.groupby("ide")["user_login"].nunique().sort_values(ascending=False)
    by_lang = (df.groupby("language")[["code_acceptances", "code_suggestions"]].sum()
                 .assign(acceptance_rate=lambda t: t.code_acceptances / t.code_suggestions.clip(lower=1))
                 .sort_values("code_suggestions", ascending=False))
    light = (days_active <= 3).sum()
    work_days = int(pd.bdate_range(start, end).size)
    low_feats = [r.feature for r in feat.itertuples() if r.share_of_active_days < 0.25]

    # ------------------------------------------------------------- charts
    fig, ax = plt.subplots(figsize=(7, 3.6))
    x = [str(w) for w in weekly["week"]]
    ax.bar(x, weekly["active_users"], color="#2F6EBA", label="Weekly active users")
    ax.axhline(n_seats, color="#C00000", linestyle="--", label=f"Seats ({n_seats})")
    for i, v in enumerate(weekly["active_users"]):
        ax.text(i, v + 0.5, str(v), ha="center", fontsize=9)
    ax.set_title("Copilot weekly active users vs seats"); ax.set_xlabel("Week starting"); ax.set_ylabel("Users")
    ax.legend(loc="lower right", fontsize=8); ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout(); fig.savefig(f"{OUT}/weekly_active_users.png", dpi=150); plt.close(fig)

    fig, ax = plt.subplots(figsize=(7, 3))
    ax.barh(feat["feature"][::-1], feat["share_of_active_days"][::-1] * 100, color="#2F6EBA")
    for i, v in enumerate(feat["share_of_active_days"][::-1] * 100):
        ax.text(v + 1, i, f"{v:.0f}%", va="center", fontsize=9)
    ax.set_xlim(0, 110); ax.set_xlabel("% of active user-days using the feature"); ax.set_title("How often each Copilot feature is used")
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout(); fig.savefig(f"{OUT}/feature_usage.png", dpi=150); plt.close(fig)

    # ------------------------------------------------------------- summary
    first, last = weekly.iloc[0], weekly.iloc[-1]
    md = f"""# Copilot adoption summary – {start.date()} to {end.date()}

**Bottom line:** {len(active)} of {n_seats} seats ({len(active)/n_seats:.0%}) used Copilot in the report window; weekly active users grew from {first.active_users} to {last.active_users}. {len(never)} seats were never used.

| Metric | Value |
|---|---|
| Seats assigned | {n_seats} |
| Active users (report window) | {len(active)} ({len(active)/n_seats:.0%} of seats) |
| Weekly active users – first week → last week | {first.active_users} → {last.active_users} |
| Median active days per active user | {days_active.median():.0f} of {work_days} working days |
| Light users (active 3 days or fewer) | {light} |
| Never-used seats | {len(never)} |
| Acceptance rate (all suggestions) | {acc_rate:.1%} |

## Feature usage
| Feature | Users who tried it (window) | Share of active user-days |
|---|---|---|
""" + "\n".join(f"| {r.feature} | {r.users} ({r.share_of_active_users:.0%}) | {r.share_of_active_days:.0%} |" for r in feat.itertuples()) + f"""

## IDEs in use (active users)
""" + "\n".join(f"- {k}: {v}" for k, v in by_ide.items()) + """

## Languages (acceptance rate)
""" + "\n".join(f"- {k}: {r.acceptance_rate:.1%} of {int(r.code_suggestions)} suggestions" for k, r in by_lang.iterrows()) + f"""

## Actions for the platform owner
- Reclaim or re-enable the {len(never)} never-used seats: {", ".join(never) if never else "none"}.
- Follow up with the {light} light users (enablement, champions) before judging impact.
- Low regular use (under 25% of active days): {", ".join(low_feats) if low_feats else "none"} – target in the next enablement session.

## Data quality
{sum(c['rows_affected'] for c in checks)} rows had issues (details in data_quality_report.csv); all were fixed or excluded before these numbers were calculated.

*Acceptance rate is an activity signal, not an impact measure – do not use it to compare individuals (M16).*
"""
    with open(f"{OUT}/adoption_summary.md", "w", encoding="utf-8") as f:
        f.write(md)

    print("\n=== ADOPTION SUMMARY ===")
    print(f"Seats {n_seats} | active {len(active)} ({len(active)/n_seats:.0%}) | never used {len(never)} | light users {light}")
    print(f"Weekly active users: {list(weekly['active_users'])}")
    print(f"Acceptance rate: {acc_rate:.1%}")
    print(feat.to_string(index=False, formatters={"share_of_active_days": "{:.0%}".format, "share_of_active_users": "{:.0%}".format}))
    print(f"\nFiles written to {OUT}/ - open adoption_summary.md")


if __name__ == "__main__":
    main()
