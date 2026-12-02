"""Fetch the Pelham Ridge Elementary dining page and merge lunches into menu.json."""
import json, re, datetime, pathlib, requests
from bs4 import BeautifulSoup

URL = "https://pres.pelhamcityschools.org/dining"
OUT = pathlib.Path("menu.json")
DAY = re.compile(r"^(Mon|Tues|Wednes|Thurs|Fri)day,\s+([A-Z][a-z]{2})\s+(\d{1,2})$")
MONTHS = {m: i for i, m in enumerate("Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split(), 1)}
STOP = ("fruit and juice offered", "in accordance with federal")

def scrape():
    html = requests.get(URL, timeout=30, headers={"User-Agent": "Mozilla/5.0"}).text
    lines = [l.strip() for l in BeautifulSoup(html, "html.parser").get_text("\n").splitlines()]
    today = datetime.date.today()
    menu, day, section = {}, None, None
    for line in filter(None, lines):
        low = line.lower()
        if low.startswith(STOP):
            section = None
            continue
        m = DAY.match(line)
        if m:
            mon, d = MONTHS[m.group(2)], int(m.group(3))
            year = today.year + (1 if mon < today.month - 6 else 0)
            day, section = f"{year}-{mon:02d}-{d:02d}", None
            continue
        if day and line in ("Breakfast", "Lunch"):
            section = line
        elif day and section == "Lunch":
            menu.setdefault(day, []).append(line)
    return menu

if __name__ == "__main__":
    old = json.loads(OUT.read_text()) if OUT.exists() else {}
    new = scrape()
    if not new:
        raise SystemExit("No lunch days found - page layout may have changed.")
    old.update(new)
    OUT.write_text(json.dumps(dict(sorted(old.items())), indent=1, ensure_ascii=False))
    print(f"Updated {len(new)} days; {len(old)} total.")
