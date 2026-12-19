#!/usr/bin/env python3
"""Daily website check for vetpraveen.in (GitHub Actions, free).
Checks the site files, refreshes sitemap lastmod + status.json.
Fails loudly (red run) if something important is broken."""
import json, re, sys, urllib.request
from datetime import datetime, timezone, timedelta
from pathlib import Path

IST = timezone(timedelta(hours=5, minutes=30))
now = datetime.now(IST)
today = now.date().isoformat()
root = Path(__file__).resolve().parent.parent
problems = []

index = (root / "index.html").read_text(encoding="utf-8")
for needle, label in [
    ("G-GPXYKS83M0", "Google Analytics tag"),
    ("cowChatBtn", "Gauri chatbot button"),
    ("dailyTipCard", "Daily tip card"),
    ("Vet Praveen", "Site name"),
]:
    if needle not in index:
        problems.append(f"index.html me {label} nahi mila")

# local assets referenced in index.html must exist in repo
for ref in sorted(set(re.findall(r'(?:src|href)="(assets/[^"]+)"', index))):
    if not (root / ref).exists():
        problems.append(f"Missing asset: {ref}")

# live site must open and carry analytics
try:
    req = urllib.request.Request("https://vetpraveen.in/", headers={"User-Agent": "vetpraveen-daily-check"})
    live = urllib.request.urlopen(req, timeout=30).read().decode("utf-8", "ignore")
    if "G-GPXYKS83M0" not in live:
        problems.append("Live site par Analytics tag nahi dikha")
except Exception as e:
    problems.append(f"Live site nahi khuli: {e}")

# refresh sitemap lastmod
sitemap = root / "sitemap.xml"
if sitemap.exists():
    txt = sitemap.read_text(encoding="utf-8")
    txt = re.sub(r"<lastmod>[^<]*</lastmod>", f"<lastmod>{today}</lastmod>", txt)
    sitemap.write_text(txt, encoding="utf-8")

status = {
    "site": "https://vetpraveen.in",
    "last_checked_ist": now.strftime("%Y-%m-%d %H:%M IST"),
    "date_ist": today,
    "ok": not problems,
    "problems": problems,
}
(root / "status.json").write_text(json.dumps(status, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(json.dumps(status, ensure_ascii=False))
sys.exit(1 if problems else 0)
