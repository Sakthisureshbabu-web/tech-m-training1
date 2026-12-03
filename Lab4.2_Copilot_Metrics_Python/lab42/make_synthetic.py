"""Lab 4.2 - generate the synthetic Copilot user-level metrics file (with planted defects).

Output: data/copilot_users_28day_synthetic.ndjson
Run:    python make_synthetic.py
Deterministic: the same file every time (seeded).

The schema is a TRAINING schema modelled on GitHub's user-level Copilot usage report.
Live field names can differ - analyse_metrics.py maps them in FIELD_MAP.
"""
import json, random, datetime as dt, os

random.seed(42)
os.makedirs("data", exist_ok=True)
ORG = "lumen-logistics-training"
START = dt.date(2026, 11, 2)
DAYS = [START + dt.timedelta(d) for d in range(28)]          # 2..29 Nov 2026
IDES = ["vscode", "vscode", "vscode", "jetbrains", "visualstudio"]
LANGS = ["python", "typescript", "java", "csharp", "sql"]

# 40 seats; adoption ramps up during the month
users = [f"dev{i:02d}-lumen" for i in range(1, 41)]
start_day = {u: random.choice(range(0, 22)) if i >= 12 else 0 for i, u in enumerate(users)}  # 12 early adopters
never = set(random.sample(users[12:], 6))                    # 6 seats never used

rows = []
for u in users:
    if u in never:
        continue
    ide = random.choice(IDES); lang = random.choice(LANGS)
    heavy = random.random() < 0.3
    for i, d in enumerate(DAYS):
        if i < start_day[u] or d.weekday() >= 5 or random.random() < 0.2:
            continue
        sug = random.randint(60, 220) if heavy else random.randint(10, 90)
        acc = int(sug * random.uniform(0.2, 0.4))
        used_chat = random.random() < 0.6
        used_agent = random.random() < (0.25 if i > 14 else 0.08)     # agent picks up in week 3-4
        used_cli = random.random() < 0.1
        rows.append({
            "day": d.isoformat(), "org": ORG, "user_login": u, "ide": ide, "language": lang,
            "used_completions": True, "used_chat": used_chat, "used_agent": used_agent, "used_cli": used_cli,
            "code_suggestions": sug, "code_acceptances": acc,
            "loc_suggested": sug * random.randint(2, 6), "loc_accepted": acc * random.randint(2, 5),
            "chat_turns": random.randint(1, 15) if used_chat else 0,
        })

# ------------------------------------------------------------- planted defects (documented in README)
defects = []
# D1: exact duplicate rows (re-download)
for r in random.sample(rows, 8):
    rows.append(dict(r)); defects.append("D1 duplicate")
# D2: same user with different login casing
for r in rows:
    if r["user_login"] == "dev05-lumen" and r["day"] >= "2026-11-16":
        r["user_login"] = "Dev05-Lumen"
defects.append("D2 login casing")
# D3: acceptances greater than suggestions
for r in random.sample(rows, 3):
    r["code_acceptances"] = r["code_suggestions"] + random.randint(5, 30); defects.append("D3 acc>sug")
# D4: negative count
rows[10]["code_suggestions"] = -40; defects.append("D4 negative")
# D5: numbers stored as strings
for r in random.sample(rows, 5):
    r["code_suggestions"] = str(r["code_suggestions"]); defects.append("D5 string number")
# D6: missing user_login
rows[25]["user_login"] = None; defects.append("D6 missing login")
# D7: day outside the report window + bad date format
rows[30]["day"] = "2026-12-05"; defects.append("D7 future day")
rows[31]["day"] = "11/20/2026"; defects.append("D7 bad date format")

random.shuffle(rows)
with open("data/copilot_users_28day_synthetic.ndjson", "w") as f:
    for i, r in enumerate(rows):
        f.write(json.dumps(r) + "\n")
        if i == 50:                                   # D8: one truncated / malformed JSON line
            f.write('{"day": "2026-11-18", "org": "lumen-logistics-training", "user_login": "dev09-lu\n')
print(f"Wrote {len(rows) + 1} lines (incl. 1 malformed) to data/copilot_users_28day_synthetic.ndjson")
print(f"Seats: {len(users)}  |  never-used seats: {len(never)}  |  planted defect instances: {len(defects) + 1}")

# Seat list (who has a Copilot seat) - live equivalent: GET /orgs/{org}/copilot/billing/seats
with open("data/seats.csv", "w") as f:
    f.write("user_login,assigned_on\n")
    for u in users:
        f.write(f"{u},2026-11-01\n")
print("Wrote data/seats.csv")
