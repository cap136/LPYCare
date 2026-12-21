"""Refresh data/school-feed.js from Lake Primary's public calendar feed. Dates already saved stay, since the feed drops old ones."""
import datetime as D, json, re, sys, urllib.request
URL = "https://lps.lakelocal.org/sndreq/generateCalendarICS.php?calendar_id=139937"
OUT = "data/school-feed.js"
raw = open(sys.argv[1], encoding="utf8").read() if len(sys.argv) > 1 else urllib.request.urlopen(
    urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0 (LPYCare calendar)"}), timeout=60).read().decode("utf8")
if "BEGIN:VCALENDAR" not in raw: sys.exit("The school's feed didn't answer with a calendar.")
raw = re.sub(r"\r?\n[ \t]", "", raw)
day = lambda s: D.date(int(s[:4]), int(s[4:6]), int(s[6:8]))
def clock(s):
    h, m = int(s[9:11]), s[11:13]
    return f"{h % 12 or 12}:{m} {'AM' if h < 12 else 'PM'}"
new = []
for b in raw.split("BEGIN:VEVENT")[1:]:
    g = lambda k: (re.search(rf"^{k}(?:;[^:\n]*)?:(.*)$", b, re.M) or ["", ""])[1].strip()
    s, e, t = g("DTSTART"), g("DTEND") or g("DTSTART"), g("SUMMARY")
    if not re.match(r"\d{8}", s) or s.endswith("Z") or not t: continue
    t = re.sub(r"\\([,;\\])", r"\1", t).replace("\\n", " ")
    t = " ".join(re.sub(r"[\U0001F000-\U0001FAFF\u2600-\u27BF\uFE0F\u200D]", "", t).split())
    a, z, tm = day(s), day(e), ""
    if "T" in s: tm = "" if s[9:13] == "0000" else clock(s) + (f" to {clock(e)}" if e != s else "")
    elif z > a: z -= D.timedelta(1)
    new.append([f"f{s[:8]}-" + re.sub(r"[^a-z0-9]+", "-", t.lower()).strip("-")[:40], str(a), str(z) if z > a else "", t, tm])
src = open(OUT, encoding="utf8").read(); head = src[:src.index("window.")]
old = json.loads(src[src.index("{"):src.rindex("}") + 1]); today = str(D.date.today())
# past dates stay; dates still to come are whatever the school lists now
ids = {x[0] for x in new}
ev = sorted([x for x in old["ev"] if x[0] not in ids and (x[2] or x[1]) < today] + new, key=lambda x: (x[1], x[3]))
if ev == old["ev"]: print("No change", len(ev)); sys.exit()
open(OUT, "w", encoding="utf8").write(head + "window.YCH_FEED=" + json.dumps({"at": today, "ev": ev}, ensure_ascii=False) + ";\n")
print("Updated", len(ev))
