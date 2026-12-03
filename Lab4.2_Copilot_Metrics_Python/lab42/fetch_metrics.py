"""Lab 4.2 - Step 1: pull Copilot usage metrics from GitHub (live org) or fall back to synthetic data.

Usage
  Live:       set GITHUB_TOKEN and run   python fetch_metrics.py --org <ORG_NAME>
  Synthetic:  python fetch_metrics.py --synthetic

Token: fine-grained PAT or GitHub App token with "Copilot metrics: read" on the organisation
(classic PAT: manage_billing:copilot or read:org). The org's "Copilot usage metrics" policy must be Enabled.

Writes
  data/copilot_users_28day.ndjson   user-level daily records
  data/seats.csv                    seat assignments (live only; synthetic already has one)

Endpoint paths and response shapes are version-sensitive - check GitHub's
"REST API endpoints for Copilot usage metrics" docs before the session and adjust ENDPOINTS if needed.
"""
import argparse, json, os, shutil, sys
import requests

API = "https://api.github.com"
ENDPOINTS = {
    "users_28day": "/orgs/{org}/copilot/metrics/reports/users-28-day/latest",
    "seats": "/orgs/{org}/copilot/billing/seats",
}
OUT = "data/copilot_users_28day.ndjson"


def headers(token):
    return {"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28"}


def get(url, token, **params):
    r = requests.get(url, headers=headers(token), params=params, timeout=60)
    if r.status_code == 403:
        sys.exit("403 Forbidden - check token permission (Copilot metrics: read) and that the org's "
                 "Copilot usage metrics policy is Enabled.")
    if r.status_code == 404:
        sys.exit("404 Not Found - wrong org name, endpoint path changed, or no report produced yet. "
                 "Run with --synthetic to continue the lab.")
    r.raise_for_status()
    return r


def fetch_users_report(org, token):
    """The report endpoint returns either data directly or signed download links to NDJSON files."""
    body = get(API + ENDPOINTS["users_28day"].format(org=org), token).json()
    links = body.get("download_links") if isinstance(body, dict) else None
    lines = 0
    with open(OUT, "w") as out:
        if links:
            for link in links:                                    # signed URLs - no auth header needed
                data = requests.get(link, timeout=120)
                data.raise_for_status()
                text = data.text.strip()
                if text:
                    out.write(text + "\n")
                    lines += text.count("\n") + 1
        elif isinstance(body, list):                              # some versions return a JSON array
            for rec in body:
                out.write(json.dumps(rec) + "\n"); lines += 1
        else:
            out.write(json.dumps(body) + "\n"); lines += 1
    print(f"Saved {lines} records to {OUT}")
    if isinstance(body, dict):
        print("Report window:", body.get("report_start_day"), "to", body.get("report_end_day"))


def fetch_seats(org, token):
    url = API + ENDPOINTS["seats"].format(org=org)
    page, seats = 1, []
    while True:
        body = get(url, token, per_page=100, page=page).json()
        batch = body.get("seats", [])
        seats += batch
        if len(batch) < 100:
            break
        page += 1
    with open("data/seats.csv", "w") as f:
        f.write("user_login,assigned_on\n")
        for s in seats:
            f.write(f"{(s.get('assignee') or {}).get('login','')},{(s.get('created_at') or '')[:10]}\n")
    print(f"Saved {len(seats)} seats to data/seats.csv")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--org", help="GitHub organisation name")
    ap.add_argument("--synthetic", action="store_true", help="use the provided synthetic file")
    a = ap.parse_args()
    os.makedirs("data", exist_ok=True)

    token = os.environ.get("GITHUB_TOKEN")
    if a.synthetic or not (a.org and token):
        src = "data/copilot_users_28day_synthetic.ndjson"
        if not os.path.exists(src):
            sys.exit("Synthetic file missing - run: python make_synthetic.py")
        shutil.copy(src, OUT)
        print(f"Using SYNTHETIC data -> {OUT}" + ("" if a.synthetic else "  (no --org or GITHUB_TOKEN set)"))
        return
    fetch_users_report(a.org, token)
    fetch_seats(a.org, token)


if __name__ == "__main__":
    main()
