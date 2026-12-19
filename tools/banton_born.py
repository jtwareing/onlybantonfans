"""Birth countries (Wikidata, matched by name and year of birth) for players who can appear in Six Degrees / The Missing Link
when the network is centred on Tom Banton. Writes net_banton.json = net.json with a new "born" map."""
import json, sys, re, time, urllib.request, urllib.parse, collections
SP = sys.argv[1]
N = json.load(open(SP + "/mm/net.json", encoding="utf-8"))
P = N["players"]; T = N["teams"]; E = N["events"]; Mt = N["matches"]; S = N["sheets"]
mem = []
for x in N["mem"].split(";"):
    v = 0; a = []
    if x:
        for y in x.split(","): v += int(y, 36); a.append(v)
    mem.append(a)
sp = collections.defaultdict(list)
for p, a in enumerate(mem):
    for s in a: sp[s].append(p)
M = next(i for i, p in enumerate(P) if p[0] == "Tom Banton")
dist = {M: 0}; fr = [M]
for d in (1, 2):
    nx = []
    for p in fr:
        for s in mem[p]:
            for o in sp[s]:
                if o not in dist: dist[o] = d; nx.append(o)
    fr = nx
NATIONS = {"England","Australia","India","South Africa","New Zealand","Pakistan","Sri Lanka","West Indies","Bangladesh","Afghanistan","Zimbabwe","Ireland"}
isFull = lambda n: not re.match(r"^[A-Z]{1,4} ", n) and " " in n
def eligible(i):
    p = P[i]
    if p[1] < 2010 or not isFull(p[0]) or dist.get(i) != 2: return False
    cc = False; intl = set()
    for s in mem[i]:
        m = Mt[S[s][0]]; ev = E[m[2]]
        if "Inter-Provincial" in ev: return False
        if "County Championship" in ev: cc = True
        if T[S[s][1]] in NATIONS: intl.add(m[0])
    return (cc and p[2] >= 40) or len(intl) >= 20
cands = sorted({i for i, d in dist.items() if d == 1} | {i for i in dist if eligible(i)})
print("dist1", sum(1 for d in dist.values() if d == 1), "pool", sum(1 for i in dist if eligible(i)), "cands", len(cands))
def run(q):
    for k in range(6):
        try:
            r = urllib.request.Request("https://query.wikidata.org/sparql", data=urllib.parse.urlencode({"query": q, "format": "json"}).encode(),
                                       headers={"User-Agent": "cricket-quiz-data/1.0", "Accept": "application/sparql-results+json"})
            return json.load(urllib.request.urlopen(r, timeout=120))["results"]["bindings"]
        except Exception as e:
            print("retry", e, file=sys.stderr); time.sleep(15)
    raise SystemExit("wikidata failed")
W = {}
def fetch(names, prop):
    vals = " ".join('"%s"@en' % n.replace('"', '') for n in names)
    q = """SELECT ?n ?p ?dob ?bcl WHERE { VALUES ?n {%s} ?p %s ?n; wdt:P106 wd:Q12299841.
    OPTIONAL{?p wdt:P569 ?dob} OPTIONAL{?p wdt:P19 ?b. ?b wdt:P17 ?bc. ?bc rdfs:label ?bcl FILTER(lang(?bcl)="en")} }""" % (vals, prop)
    for b in run(q):
        o = W.setdefault(b["n"]["value"], {}).setdefault(b["p"]["value"], {"dob": None, "bc": set()})
        if "dob" in b: o["dob"] = b["dob"]["value"][:4]
        if "bcl" in b: o["bc"].add(b["bcl"]["value"])
names = sorted({P[i][0] for i in cands})
for i in range(0, len(names), 200): fetch(names[i:i + 200], "rdfs:label"); time.sleep(1.5)
miss = [n for n in names if n not in W]
for i in range(0, len(miss), 200): fetch(miss[i:i + 200], "skos:altLabel"); time.sleep(1.5)
WI = {"Barbados","Jamaica","Trinidad and Tobago","Guyana","Saint Vincent and the Grenadines","Antigua and Barbuda","Grenada","Saint Lucia","Dominica","Saint Kitts and Nevis","Anguilla","Montserrat","British Virgin Islands","United States Virgin Islands","Sint Maarten","Saint Martin"}
MAP = {"Kingdom of England": "United Kingdom", "Kingdom of Great Britain": "United Kingdom", "Kingdom of the Netherlands": "Netherlands", "People's Republic of China": "China"}
DROP = {"British Empire", "Dutch Republic", "British Raj"}
born = {}; why = collections.Counter()
for i in cands:
    n, last = P[i][0], P[i][1]
    its = [v for v in W.get(n, {}).values() if not v["dob"] or last - 48 <= int(v["dob"]) <= last - 14]
    cs = set()
    for v in its:
        s = {("West Indies" if c in WI else MAP.get(c, c)) for c in v["bc"] if c not in DROP}
        if len(s) == 1: cs |= s
        elif len(s) > 1: cs.add(None)
    if not its: why["no match"] += 1
    elif not cs: why["no birthplace"] += 1
    elif len(cs) > 1 or None in cs: why["ambiguous"] += 1
    else: born[str(i)] = cs.pop(); why["ok"] += 1
print(why)
s = open(SP + "/mm/net.json", encoding="utf-8").read().rstrip()
cut = s.rindex(',"born":')
s = s[:cut] + ',"born":' + json.dumps(dict(sorted(born.items(), key=lambda kv: int(kv[0]))), separators=(",", ":"), ensure_ascii=False) + "}"
json.loads(s)
open(SP + "/net_banton.json", "w", encoding="utf-8", newline="").write(s)
print("written", len(born))
