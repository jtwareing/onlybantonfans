"""Every Banton match on Cricsheet (any team): date, team, opposition, format, event, stage, result, his innings."""
import json, zipfile, sys, collections
SP = sys.argv[1]; B = "25f7b7d6"
z = zipfile.ZipFile(SP + "/csall/all_male_json.zip")
out = []
for fn in z.namelist():
    if not fn.endswith(".json"): continue
    raw = z.read(fn)
    if B.encode() not in raw: continue
    j = json.loads(raw); info = j["info"]; reg = info["registry"]["people"]
    me = next((n for n, i in reg.items() if i == B), None)
    team = next((t for t, pl in info["players"].items() if me in pl), None)
    if not team: continue
    opp = next(t for t in info["players"] if t != team)
    inns = []
    for inn in j.get("innings", []):
        if inn.get("super_over") or inn["team"] != team: continue
        r = b = 0; seen = False; out_ = None
        for ov in inn.get("overs", []):
            for dl in ov["deliveries"]:
                if me in (dl["batter"], dl["non_striker"]): seen = True
                if dl["batter"] == me:
                    r += dl["runs"]["batter"]; b += "wides" not in dl.get("extras", {})
                for w in dl.get("wickets", []):
                    if w["player_out"] == me: out_ = w["kind"]; seen = True
        if seen: inns.append([r, b, out_ is None or out_ == "retired hurt"])
    o = info.get("outcome", {})
    out.append({"id": fn.split("/")[-1][:-5], "d": info["dates"][0], "team": team, "opp": opp, "mt": info["match_type"],
                "ev": (info.get("event") or {}).get("name", ""), "st": (info.get("event") or {}).get("stage"),
                "win": o.get("winner") or o.get("eliminator"), "res": o.get("result"), "venue": info.get("venue", ""), "inns": inns})
out.sort(key=lambda m: (m["d"], m["id"]))
json.dump(out, open(SP + "/banton_all.json", "w", encoding="utf-8"), ensure_ascii=False)
print(len(out))
c = collections.OrderedDict()
for m in out:
    k = m["team"]; e = c.setdefault(k, {"first": m["d"], "last": m["d"], "n": 0, "id": m["id"], "ev": collections.Counter(), "mt": collections.Counter()})
    e["last"] = m["d"]; e["n"] += 1; e["ev"][m["ev"].split(" 20")[0]] += 1; e["mt"][m["mt"]] += 1
for k, e in c.items(): print(k, e["first"], e["last"], e["n"], e["id"], dict(e["mt"]), e["ev"].most_common(3))
