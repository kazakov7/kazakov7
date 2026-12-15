"""Read public GitHub data. A failed refresh leaves the existing snapshot intact."""
import argparse
import concurrent.futures
import datetime as dt
import html
import json
import os
import re
import urllib.parse
import urllib.request
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
USER = "kazakov7"

def fetch(url, *, api=False):
    headers = {"User-Agent": "kevin-public-readme/1.0"}
    if api:
        headers["Accept"] = "application/vnd.github+json"
        token = os.environ.get("GH_TOKEN")
        if token:
            headers["Authorization"] = f"Bearer {token}"
    with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=20) as response:
        return response.read().decode()

def api(path):
    return json.loads(fetch("https://api.github.com/" + path, api=True))

def activity(page):
    levels = {}
    for tag in re.findall(r"<(?:td|div)\b[^>]*\bdata-date=\x22[^>]+>", page):
        attr = dict(re.findall(r'([\w-]+)="([^"]*)"', tag))
        if "data-level" in attr:
            date = dt.date.fromisoformat(attr["data-date"])
            levels[date] = int(attr["data-level"])
    if len(levels) < 300:
        raise ValueError("Could not read the public contribution calendar")
    days = sorted(levels)
    # GitHub can include alignment cells at the start of its first week.
    days = days[-366:]
    day_set = set(days)
    current, streak, best = [], [], []
    previous = None
    for date in days:
        if levels[date]:
            current = current + [date] if previous and date - previous == dt.timedelta(days=1) else [date]
            if len(current) > len(best):
                best = current[:]
        else:
            current = []
        previous = date
    streak = [d.isoformat() for d in best]
    match = re.search(r'([\d,]+)\s+contributions?\s+in the last year', html.unescape(page))
    return {"levels": {d.isoformat(): levels[d] for d in days if d in day_set},
            "longest": streak, "total": int(match[1].replace(",", "")) if match else None}

def repos():
    result = []
    for page in range(1, 11):
        batch = api(f"users/{USER}/repos?type=owner&per_page=100&page={page}")
        result.extend(r for r in batch if not r["fork"] and not r["private"] and r["owner"]["login"] == USER)
        if len(batch) < 100:
            return result
    raise ValueError("Repository pagination limit reached")

def count(endpoint, query):
    return api(f"search/{endpoint}?" + urllib.parse.urlencode({"q":query,"per_page":1}))["total_count"]

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--calendar", type=Path)
    args = p.parse_args()
    cal = activity(args.calendar.read_text() if args.calendar else fetch(f"https://github.com/users/{USER}/contributions"))
    owned = repos()
    main_lang = Counter()
    with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:
        for counts in pool.map(lambda r: api(f"repos/{USER}/{r['name']}/languages"), owned):
            main_lang.update(counts)
        futures = [pool.submit(count,e,q) for e,q in [
            ("commits", f"author:{USER}"), ("issues", f"author:{USER} is:pr"), ("issues", f"author:{USER} is:issue")
        ]]
        stat = [f.result() for f in futures]
    values = {
        "as_of": dt.datetime.now(dt.timezone.utc).date().isoformat(), "calendar": cal,
        "counts": dict(zip(("Commits","PRs","Issues","Stars","Repos"), stat + [sum(r["stargazers_count"] for r in owned),len(owned)])),
        "languages": dict(main_lang.most_common()),
    }
    if not main_lang:
        raise ValueError("GitHub returned no language data")
    dest = ROOT / "assets/readme/public-data.json"
    dest.write_text(json.dumps(values, indent=2) + "\n")

if __name__ == "__main__":
    main()
