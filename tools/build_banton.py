"""Build Tom Banton match data from Cricsheet's all_male_json.zip.
Output: banton.json with MULL-style data (players, matches), other teams per player, T20 batting records."""
import json, zipfile, csv, collections, sys

SP = sys.argv[1]
CS = SP + "/csall/"
BANTON = "25f7b7d6"
OWN = {"Somerset", "England"}

people = {r["identifier"]: r for r in csv.DictReader(open(CS + "people.csv", encoding="utf-8"))}
alt = collections.defaultdict(list)
for r in csv.DictReader(open(CS + "names.csv", encoding="utf-8")):
    alt[r["identifier"]].append(r["name"])

def full_name(pid, fallback):
    for n in alt.get(pid, []):
        t = n.split()
        if len(t) >= 2 and not (t[0].isupper() and len(t[0]) <= 4) and "'" not in t[0]:
            return n
    return fallback

def comp_label(info, team):
    mt = info.get("match_type"); ev = (info.get("event") or {}).get("name", "")
    if team == "England":
        return {"Test": "Test", "ODI": "ODI", "IT20": "T20I", "T20": "T20I"}.get(mt, mt)
    if "County Championship" in ev: return "County Championship"
    if "Bob Willis" in ev: return "Bob Willis Trophy"
    if "One-Day Cup" in ev or "One Day Cup" in ev or "Royal London" in ev: return "One-Day Cup"
    if "Blast" in ev or "T20" in ev: return "T20 Blast"
    return ev or mt

def result_text(info):
    o = info.get("outcome", {})
    if "winner" in o:
        by = o.get("by", {})
        if "innings" in by:
            s = f"{o['winner']} won by an innings and {by.get('runs', 0)} runs"
        elif "runs" in by:
            s = f"{o['winner']} won by {by['runs']} run{'s' if by['runs'] != 1 else ''}"
        elif "wickets" in by:
            s = f"{o['winner']} won by {by['wickets']} wicket{'s' if by['wickets'] != 1 else ''}"
        else:
            s = f"{o['winner']} won"
        if o.get("method"): s += f" ({o['method']})"
        if o.get("eliminator"): s = f"Match tied ({o['eliminator']} won the Super Over)"
        return s
    r = o.get("result")
    if r == "draw": return "Match drawn"
    if r == "tie":
        return f"Match tied ({o['eliminator']} won the Super Over)" if o.get("eliminator") else "Match tied"
    if r == "no result": return "No result"
    return r or ""

PL = []; PIDX = {}
def pidx(pid, cs_name):
    if pid not in PIDX:
        PIDX[pid] = len(PL)
        PL.append([full_name(pid, cs_name), cs_name, (people.get(pid) or {}).get("key_cricinfo", "")])
    return PIDX[pid]

teams_of = collections.defaultdict(set)              # player id -> every team on Cricsheet
t20 = collections.defaultdict(lambda: [0, 0, 0])     # player id -> [innings, runs, outs]
t20_last = {}                                        # player id -> (date, team) latest T20
t20_mates = set()                                    # T20 teammates/opponents of Banton (any team)
matches = []; latest = ""
BOWLER_KINDS = {"bowled", "caught", "lbw", "stumped", "caught and bowled", "hit wicket"}

z = zipfile.ZipFile(CS + "all_male_json.zip")
names = [n for n in z.namelist() if n.endswith(".json")]
for k, fn in enumerate(names):
    j = json.loads(z.read(fn))
    info = j["info"]; reg = info.get("registry", {}).get("people", {})
    d = info["dates"][0]; latest = max(latest, d)
    for team, pl in info["players"].items():
        for n in pl:
            if n in reg: teams_of[reg[n]].add(team)
    mt = info.get("match_type")
    is_t20 = mt in ("T20", "IT20") and "Hundred" not in (info.get("event") or {}).get("name", "")   # The Hundred isn't T20
    banton_team = next((t for t, pl in info["players"].items() if any(reg.get(n) == BANTON for n in pl)), None)
    # T20 batting records
    if is_t20:
        for inn in j.get("innings", []):
            if inn.get("super_over"): continue
            seen = set(); outs = set(); runs = collections.Counter()
            for ov in inn.get("overs", []):
                for dl in ov["deliveries"]:
                    seen.add(dl["batter"]); seen.add(dl["non_striker"])
                    runs[dl["batter"]] += dl["runs"]["batter"]
                    for w in dl.get("wickets", []):
                        if w["kind"] != "retired hurt": outs.add(w["player_out"]); seen.add(w["player_out"])
            for n in seen:
                pid = reg.get(n)
                if not pid: continue
                r = t20[pid]; r[0] += 1; r[1] += runs[n]; r[2] += n in outs
                if d >= t20_last.get(pid, ("", ""))[0]: t20_last[pid] = (d, inn["team"])
        if banton_team:
            for t, pl in info["players"].items():
                for n in pl:
                    if n in reg and reg[n] != BANTON: t20_mates.add(reg[n])
    if banton_team not in OWN: continue
    # ---- a Banton match for Somerset or England ----
    opp = next(t for t in info["players"] if t != banton_team)
    mid = fn.split("/")[-1][:-5]
    xi = [pidx(reg[n], n) for n in info["players"][banton_team] if reg.get(n) != BANTON]
    oxi = [pidx(reg[n], n) for n in info["players"][opp]]
    byname = {n: pidx(reg[n], n) for t in info["players"] for n in info["players"][t] if reg.get(n) != BANTON and n in reg}
    me = next(n for n in info["players"][banton_team] if reg.get(n) == BANTON)
    fname = lambda n: PL[byname[n]][0] if n in byname else n
    tp = {}; bat = []; bowl = []; wk = []; ct = []
    team_inns = 0
    for inn in j.get("innings", []):
        if inn.get("super_over"): continue
        order = []
        def appear(n):
            if n not in order: order.append(n)
        balls = collections.Counter(); runs = collections.Counter(); out = {}
        b_runs = 0; b_balls = 0; b_wk = 0
        for ov in inn.get("overs", []):
            for dl in ov["deliveries"]:
                appear(dl["batter"]); appear(dl["non_striker"])
                ex = dl.get("extras", {})
                runs[dl["batter"]] += dl["runs"]["batter"]
                if "wides" not in ex: balls[dl["batter"]] += 1
                if dl["bowler"] == me:
                    b_runs += dl["runs"]["batter"] + ex.get("wides", 0) + ex.get("noballs", 0)
                    if "wides" not in ex and "noballs" not in ex: b_balls += 1
                for w in dl.get("wickets", []):
                    po = w["player_out"]; appear(po); out[po] = (w, dl["bowler"])
                    fl = [f.get("name") for f in w.get("fielders", []) if f.get("name")]
                    if dl["bowler"] == me and w["kind"] in BOWLER_KINDS:
                        b_wk += 1
                        if po in byname: wk.append([byname[po], w["kind"], None, po])
                    elif me in fl and w["kind"] in ("caught", "run out", "stumped") and po in byname:
                        ct.append([byname[po], w["kind"], None, byname.get(dl["bowler"]) if w["kind"] != "run out" else None, po])
        pos = {n: i + 1 for i, n in enumerate(order)}
        for e in wk + ct:
            if e[2] is None and len(e) and e[-1] in pos: e[2] = pos[e[-1]]
        if inn["team"] == banton_team:
            team_inns += 1
            if team_inns == 1:
                for n, p in pos.items():
                    if n in byname and byname[n] in xi: tp[str(byname[n])] = p
            if me in pos:
                if me in out:
                    w, bw = out[me]; kind = w["kind"]
                    fl = [fname(f["name"]) for f in w.get("fielders", []) if f.get("name")]
                    how = {"bowled": f"b {fname(bw)}", "lbw": f"lbw b {fname(bw)}",
                           "caught": f"c {fl[0] if fl else 'sub'} b {fname(bw)}", "caught and bowled": f"c & b {fname(bw)}",
                           "stumped": f"st {fl[0] if fl else ''} b {fname(bw)}", "hit wicket": f"hit wicket b {fname(bw)}",
                           "run out": f"run out ({fl[0]})" if fl else "run out"}.get(kind, kind)
                    bwi = byname.get(bw) if kind in BOWLER_KINDS else None
                    if kind == "retired hurt": how, bwi = "retired hurt", None
                else:
                    how, bwi = "not out", None
                bat.append([runs[me], balls[me], how, bwi])
        elif b_balls or b_runs:
            bowl.append([f"{b_balls // 6}" + (f".{b_balls % 6}" if b_balls % 6 else ""), b_runs, b_wk])
    for e in wk + ct: e.pop()   # drop the helper name
    ev = info.get("event") or {}
    matches.append({"id": mid, "d": d, "c": comp_label(info, banton_team), "t": banton_team, "o": opp,
                    "v": info.get("venue", ""), "st": ev.get("stage"), "r": result_text(info),
                    "xi": xi, "tp": tp, "oxi": oxi, "bat": bat, "bowl": bowl, "wk": wk, "ct": ct})
    if k % 2000 == 0: print(k, file=sys.stderr)

matches.sort(key=lambda m: (m["d"], m["id"]))
ci_of = {pid: (people.get(pid) or {}).get("key_cricinfo", "") for pid in teams_of}
id_of_idx = {v: k for k, v in PIDX.items()}
mates = {i for m in matches for i in m["xi"]}
other = {PL[i][2]: sorted(t for t in teams_of[id_of_idx[i]] if t != "Somerset") for i in mates if PL[i][2]}
bt = t20[BANTON]
avg = {"banton": {"inns": bt[0], "runs": bt[1], "outs": bt[2], "bat": round(bt[1] / bt[2], 2), "date": latest},
       "players": []}
for pid in t20_mates:
    i_, r_, o_ = t20[pid]
    if i_ >= 20 and o_ >= 10 and ci_of.get(pid):
        nm = alt.get(pid) and full_name(pid, people[pid]["name"]) or people[pid]["name"]
        avg["players"].append({"ci": ci_of[pid], "name": nm, "inns": i_, "runs": r_, "bat": round(r_ / o_, 2), "team": t20_last[pid][1]})
avg["players"].sort(key=lambda p: p["ci"])
json.dump({"players": PL, "matches": matches, "other": other, "avg": avg, "latest": latest},
          open(SP + "/banton.json", "w", encoding="utf-8"), ensure_ascii=False)
print("matches", len(matches), collections.Counter(m["c"] for m in matches), "players", len(PL), "mates", len(mates),
      "avg pool", len(avg["players"]), "banton t20", avg["banton"], "latest", latest)
