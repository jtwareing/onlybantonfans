"""Fill in full names for players Cricsheet only gives initials for: Wikidata label by Cricinfo ID, else net.json's name for the same match and team."""
import json, sys, time, urllib.request, urllib.parse, re
SP = sys.argv[1]
B = json.load(open(SP + "/banton.json", encoding="utf-8"))
PL = B["players"]
def initial_style(n, short):
    return n == short or re.match(r"^[A-Z]{1,4} ", n)
need = sorted({p[2] for p in PL if p[2] and initial_style(p[0], p[1])} | {p["ci"] for p in B["avg"]["players"] if re.match(r"^[A-Z]{1,4} ", p["name"])})
print("need", len(need))
def run(q):
    for k in range(5):
        try:
            r = urllib.request.Request("https://query.wikidata.org/sparql", data=urllib.parse.urlencode({"query": q, "format": "json"}).encode(),
                                       headers={"User-Agent": "cricket-quiz-data/1.0", "Accept": "application/sparql-results+json"})
            return json.load(urllib.request.urlopen(r, timeout=120))["results"]["bindings"]
        except Exception as e:
            print("retry", e, file=sys.stderr); time.sleep(10)
    raise SystemExit("wikidata failed")
lab = {}
for i in range(0, len(need), 250):
    vals = " ".join(f'"{c}"' for c in need[i:i + 250])
    for b in run(f'SELECT ?ci ?l WHERE {{ VALUES ?ci {{{vals}}} ?p wdt:P2697 ?ci; rdfs:label ?l FILTER(lang(?l)="en") }}'):
        lab.setdefault(b["ci"]["value"], b["l"]["value"])
    time.sleep(2)
# net.json fallback: same match id and team, same surname
N = json.load(open(SP + "/mm/net.json", encoding="utf-8"))
mem = []
for x in N["mem"].split(";"):
    v = 0; a = []
    if x:
        for y in x.split(","): v += int(y, 36); a.append(v)
    mem.append(a)
by_sheet = {}
for p, a in enumerate(mem):
    for s in a: by_sheet.setdefault(s, []).append(p)
sheet_of = {}
for s, (m, t, o) in enumerate(N["sheets"]):
    sheet_of[(N["matches"][m][0], N["teams"][t])] = s
netname = {}
for m in B["matches"]:
    for side, team in (("xi", m["t"]), ("oxi", m["o"])):
        s = sheet_of.get((m["id"], team))
        if s is None: continue
        cands = [N["players"][p][0] for p in by_sheet.get(s, [])]
        for i in m[side]:
            short = PL[i][1]; sur = short.split()[-1]
            hit = [c for c in cands if c.split()[-1] == sur and c[0] == short[0]]
            if len(hit) == 1: netname.setdefault(i, hit[0])
fixed = 0; left = []
for i, p in enumerate(PL):
    if not initial_style(p[0], p[1]): continue
    n = lab.get(p[2]) or (netname.get(i) if not re.match(r"^[A-Z]{1,4} ", netname.get(i, "X Y")) else None)
    if n:
        p[0] = re.sub(r"\s*\(.*?\)$", "", n); fixed += 1
    else:
        left.append(p[1])
for a in B["avg"]["players"]:
    if re.match(r"^[A-Z]{1,4} ", a["name"]) and a["ci"] in lab: a["name"] = re.sub(r"\s*\(.*?\)$", "", lab[a["ci"]])
json.dump(B, open(SP + "/banton.json", "w", encoding="utf-8"), ensure_ascii=False)
mates = {i for m in B["matches"] for i in m["xi"]}
print("fixed", fixed, "still initials", len(left), "of which teammates:", [PL[i][1] for i in mates if initial_style(PL[i][0], PL[i][1])])
print("avg still initials", sum(1 for a in B["avg"]["players"] if re.match(r"^[A-Z]{1,4} ", a["name"])))
