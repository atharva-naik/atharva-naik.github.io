"""Refresh the Google Scholar numbers in stats.json. Run: python3 scripts/update_stats.py
To add a paper, add an entry under "papers" in stats.json ("gs" = how its Scholar title starts, "first" = first author)."""
import datetime, html, json, pathlib, re, subprocess, sys

URL = "https://scholar.google.com/citations?user=wTTF4yYAAAAJ&hl=en&pagesize=100"
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 Chrome/140 Safari/537.36"
path = pathlib.Path(__file__).resolve().parent.parent / "stats.json"
norm = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())

page = subprocess.run(["curl", "-s", "-m", "20", "-A", UA, URL], capture_output=True, text=True, errors="replace").stdout
totals = re.findall(r'gsc_rsb_std">(\d+)', page)
years = re.findall(r'gsc_g_t"[^>]*>(\d+)', page)
counts = re.findall(r'gsc_g_al">(\d+)', page)
if len(totals) < 6 or not years or len(years) != len(counts):
    sys.exit("Scholar did not return the profile; stats.json is unchanged.")

rows = {}
for r in re.findall(r'<tr class="gsc_a_tr">(.*?)</tr>', page, flags=re.S):
    title = html.unescape(re.search(r'class="gsc_a_at"[^>]*>(.*?)</a>', r, flags=re.S).group(1))
    cites = re.search(r'class="gsc_a_ac[^"]*"[^>]*>(\d*)', r).group(1)
    rows[norm(title)] = int(cites or 0)

d = json.loads(path.read_text())
for p in d["papers"]:
    hits = [c for t, c in rows.items() if t.startswith(norm(p["gs"]))]
    if len(hits) == 1:
        p["citations"] = hits[0]
    else:
        print(f'{len(hits)} Scholar matches, left as is: {p["title"]}')
d["scholar"] = {"updated": datetime.date.today().isoformat(), "citations": int(totals[0]), "h_index": int(totals[2]),
                "i10_index": int(totals[4]), "per_year": [[int(y), int(c)] for y, c in zip(years, counts)]}
path.write_text(json.dumps(d, indent=1, ensure_ascii=False) + "\n")
print(d["scholar"])
