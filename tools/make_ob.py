"""Make the Only Banton Fans page from the Mullaney Magic page plus banton.json."""
import json, re, sys, collections
SP = sys.argv[1]
s = open(SP + "/mm/index.html", encoding="utf-8").read()
B = json.load(open(SP + "/banton.json", encoding="utf-8"))
A = json.load(open(SP + "/banton_all.json", encoding="utf-8"))

def rep(a, b, count=1):
    global s
    n = s.count(a)
    assert n == count, (n, a[:90])
    s = s.replace(a, b)

def region(start, end, new, keep_end=True):
    """Replace from marker `start` up to marker `end` (end kept unless keep_end is False)."""
    global s
    i = s.index(start); j = s.index(end, i)
    if not keep_end: j += len(end)
    s = s[:i] + new + s[j:]

# ---------- data ----------
L = s.split("\n")
def setline(prefix, new):
    k = next(i for i, l in enumerate(L) if l.startswith(prefix)); L[k] = new
def dropline(prefix):
    k = next(i for i, l in enumerate(L) if l.startswith(prefix)); del L[k]
J = lambda o: json.dumps(o, ensure_ascii=False, separators=(",", ":"))
setline("<script>window.MULL=", "<script>window.MULL=" + J({"players": B["players"], "matches": B["matches"]}) + ";</script>")
setline("<script>window.MULLDLE=", "<script>window.MULLDLE=" + J(B["other"]) + ";</script>")
setline("<script>window.AVGS=", "<script>window.AVGS=" + J(B["avg"]) + ";</script>")
setline("<script>window.CLUBMATES=", "<script>window.CLUBMATES=[];</script>")
dropline("<script>window.DAYLIFE=")
dropline("<script>window.DOB=")
s = "\n".join(L)

# ---------- head, colours, hero, tabs, footer ----------
rep('content="A fan quiz club for the Steven Mullaney faithful."', 'content="A fan quiz club for the Tom Banton faithful."')
rep('<meta name="theme-color" content="#00573f">', '<meta name="theme-color" content="#151515">')
rep("<title>Mullaney Magic</title>", "<title>Only Banton Fans</title>")
rep("/* Layout: a county scorebook. Green-and-gold Notts band up top with the Lord's photo; quizzes as scorebook cards; career as a capped-player timeline. */",
    "/* Layout: a county scorebook. Black-and-pink Somerset band up top; quizzes as scorebook cards; career as a capped-player timeline. */")
for a, b in [("--bg:#eef4ec;        /* pale outfield green; one light look in every theme */", "--bg:#f5f0f2;        /* pale pink-grey; one light look in every theme */"),
             ("--ink:#0d2a1d;", "--ink:#1b1417;"), ("--muted:#4f6559;", "--muted:#5f5459;"),
             ("--green:#00573f;     /* Notts green */", "--green:#151515;     /* Somerset black */"), ("--green-2:#0b7a52;", "--green-2:#3a3a3a;"),
             ("--gold:#f2b705;      /* Notts gold */", "--gold:#e8338a;      /* Somerset T20 pink */"), ("--gold-ink:#7a5a00;", "--gold-ink:#a3195b;"),
             ("--on-green:#f7f3e3;", "--on-green:#fbf6f8;"), ("--line:#cfdcd2;", "--line:#e3d7dc;"), ("--pale:#f7faf5;", "--pale:#fbf8f9;"),
             ("0 6px 16px rgba(13,42,29,.10)", "0 6px 16px rgba(27,20,23,.10)")]:
    rep(a, b)
rep('(Un)official Fan Club · Trent Bridge end</div>', '(Un)official Fan Club · Taunton</div>')
rep("""<h1>If you cannot handle the <span class="hl">heat</span>, get out of Mullaney's kitchen</h1>""",
    """<h1>How well do you know <span class="hl">England's Captain</span>?</h1>""")
rep("A fan-run quiz club for the Steven Mullaney faithful.", "A fan-run quiz club for the Tom Banton faithful.")
rep('<img src="img/tb-2022.jpg" alt="Steven Mullaney lifting the County Championship Division Two trophy at Trent Bridge" width="720" height="407">',
    '<img src="img/hero.jpg" alt="Tom Banton in England kit, walking off with his bat and his tongue out" width="738" height="414">')
rep('<svg class="i"><use href="#i-cap"/></svg>Mulldle</button>', '<svg class="i"><use href="#i-cap"/></svg>Bantle</button>')
rep('\n    <button role="tab" id="tab-day" aria-selected="false" data-tab="day"><svg class="i"><use href="#i-camera"/></svg>A Day in the Life</button>', "")
rep('Better Than Mull?</button>', 'Better Than Banton?</button>')
rep('\n  <section id="day" role="tabpanel" hidden><div id="daylife"></div></section>\n', "")
rep("Season by season, since 2014. All formats combined.", "Season by season for Somerset and England, since 2017. All formats combined.")
region("  <footer>", "  </footer>", """  <footer>
    <div>Match data: <a href="https://cricsheet.org" target="_blank" rel="noopener">Cricsheet</a>, up to """ + "{LATEST}" + """. The quizzes cover Banton's Somerset and England matches: County Championship, Bob Willis Trophy, One-Day Cup, T20 Blast, ODIs and T20 internationals.</div>
    <div>Franchise and Hundred matches count for Six Degrees, The Missing Link and Better Than Banton?, but not the quizzes. Affectionate site made by fans; not affiliated with Tom Banton, Somerset CCC or the ECB.</div>
    <div class="kofi"><span>Enjoying Only Banton Fans?</span><a class="kofi-btn" href="https://ko-fi.com/jameswareing" target="_blank" rel="noopener">☕ Buy the scorer a coffee</a></div>
""")
rep("""<!-- Cloudflare Web Analytics --><script type='module' src='https://static.cloudflareinsights.com/beacon.min.js' data-cf-beacon='{"token": "d602a9522b274554a1ad3c1ffa2a19d5"}'></script><!-- End Cloudflare Web Analytics -->\n""", "")
latest = B["latest"]
import datetime
s = s.replace("{LATEST}", datetime.date.fromisoformat(latest).strftime("%-d %B %Y") if sys.platform != "win32" else datetime.date.fromisoformat(latest).strftime("%#d %B %Y"))

# ---------- basics ----------
rep('const COMP={"County Championship":"CC","Bob Willis Trophy":"BWT","One-Day Cup":"One-Day","T20 Blast":"Blast","The Hundred":"Hundred"};',
    'const COMP={"County Championship":"CC","Bob Willis Trophy":"BWT","One-Day Cup":"One-Day","T20 Blast":"Blast","ODI":"ODI","T20I":"T20I"};')
rep('const howShort=h=>h.startsWith("lbw")?"lbw":h.startsWith("b ")?"bowled":h.startsWith("st ")?"stumped":h.startsWith("c & b")?"c&b":"caught";',
    'const howShort=h=>h.startsWith("lbw")?"lbw":h.startsWith("b ")?"bowled":h.startsWith("st ")?"stumped":h.startsWith("c & b")?"c&b":h.startsWith("hit")?"hit wicket":"caught";')
rep('const label=s=>s==="all"?"2014 to 2023":s;', 'const SPAN=`${seasons[0]} to ${seasons[seasons.length-1]}`;\nconst label=s=>s==="all"?SPAN:s;')
region("/* Career totals, all formats", "/* name matching */",
       """/* Somerset and England figures on Cricsheet (the matches the quizzes use) */
$("#chips").innerHTML=[[MS.length,"Somerset & England games"],[totalRuns.toLocaleString("en-GB"),"runs"],[MS.reduce((a,m)=>a+m.bat.filter(b=>b[0]>=100).length,0),"hundreds"],[mates.size,"teammates"]].map(([n,l])=>`<span class="chip"><b>${n}</b> ${l}</span>`).join("");

""")

# ---------- quizzes + Caps & Colours ----------
teams = collections.OrderedDict()
for m in A:
    e = teams.setdefault(m["team"], {"first": m["d"], "last": m["d"], "n": 0, "id": m["id"], "ev": collections.Counter()})
    e["last"] = m["d"]; e["n"] += 1
    ev = re.sub(r"^(NatWest |Vitality |Specsavers |LV= |Royal London )", "", re.sub(r"\s*\d{4}(/\d{2,4})?", "", m["ev"])).replace(" Men's Competition", "").replace(" Men", "")
    if "Blast" in ev: ev = "T20 Blast"
    elif "County Championship" in ev: ev = "County Championship"
    elif "One-Day Cup" in ev: ev = "One-Day Cup"
    if m["team"] == "England": ev = {"T20": "T20 internationals", "ODI": "ODIs"}.get(m["mt"], ev)
    e["ev"][ev] += 1
KEYS = {"Somerset": ["somerset"], "England": ["england"], "Brisbane Heat": ["brisbaneheat", "brisbane", "heat"], "Peshawar Zalmi": ["peshawarzalmi", "peshawar", "zalmi"],
        "Kolkata Knight Riders": ["kolkataknightriders", "kkr", "kolkata", "knightriders"], "Quetta Gladiators": ["quettagladiators", "quetta", "gladiators"],
        "Welsh Fire": ["welshfire"], "Colombo Stars": ["colombostars", "colombo"], "Gulf Giants": ["gulfgiants"], "Northern Superchargers": ["northernsuperchargers", "superchargers"],
        "Dubai Capitals": ["dubaicapitals", "dubai"], "Fortune Barishal": ["fortunebarishal", "barishal", "barisal"], "Trent Rockets": ["trentrockets", "rockets"],
        "MI Emirates": ["miemirates", "emirates"], "Sharjah Warriorz": ["sharjahwarriorz", "sharjahwarriors", "sharjah", "warriorz"]}
def yrs(e):
    a, b = e["first"][:4], e["last"][:4]
    return a if a == b else f"{a} to {b}"
team_js = ",\n".join(
    ' {n:%s,k:%s,src:ci("%s"),clue:%s}' % (json.dumps(t), json.dumps(KEYS.get(t, [re.sub("[^a-z]", "", t.lower())])), e["id"],
                                          json.dumps(f"{' & '.join(k for k, _ in e['ev'].most_common(2))} · {yrs(e)} · {e['n']} game{'s' if e['n'] != 1 else ''}"))
    for t, e in teams.items())
region("const QUIZZES=[", "/* scoring */", """const QUIZZES=[
 {key:"dressing",icon:"cap",title:"The Dressing Room",blurb:"Name everyone who shared an XI with Banton.",type:"list",
  build:s=>collect(inSeason(s),m=>m.xi.map(p=>[p,{pos:m.tp[p]}])),
  clue:it=>{const teams=[...new Set(it.ev.map(e=>e.m.t))];const pos=it.ev.map(e=>e.pos).filter(Boolean);const md=pos.length?mode(pos):null;
    return `${teams.join(" & ")} · ${md?`usually No.${md[0]}`:"never batted with him"} · ${it.ev.length} game${it.ev.length>1?"s":""} together`}},
 {key:"skipper",icon:"ball",title:"Who Got Banton?",blurb:"Name the bowlers who got Banton out.",type:"list",
  build:s=>collect(inSeason(s),m=>m.bat.filter(b=>b[3]!=null).map(b=>[b[3],{runs:b[0],how:b[2]}])),
  clue:it=>moreTxt(it.ev.map(e=>`${e.m.o}, had him ${howShort(e.how)} for ${e.runs} (${COMP[e.m.c]} ${yy(e.m.d)})`),2)},
 {key:"hands",icon:"hands",title:"Safe Hands",blurb:"Name the batters Banton caught, stumped or ran out.",type:"list",
  build:s=>collect(inSeason(s),m=>m.ct.map(c=>[c[0],{how:c[1],pos:c[2],bw:c[3]}])),
  clue:it=>moreTxt(it.ev.map(e=>`${e.m.o} ${posTxt(e.pos)}, ${e.how==="run out"?"run out":e.how==="stumped"?`stumped off ${sur(e.bw)}`:`off ${sur(e.bw)}`} (${COMP[e.m.c]} ${yy(e.m.d)})`),2)},
 {key:"super",icon:"six",title:"Super Over",blurb:"Six multiple-choice deliveries from the scorecards.",type:"mc"},
 {key:"caps",icon:"badge",title:"Caps & Colours",blurb:"Every team he has played for on the scorecards. Not season-specific.",type:"teams"},
];

/* Every team Banton has played for on Cricsheet, with his first match for each as the source */
const TEAMS=[
""" + team_js + """
];

""")
rep('title="Caps & Colours"; sub="Every team Steven Mullaney played for, from youth cricket to retirement. Counties, franchises and representative sides all count.";',
    'title="Caps & Colours"; sub="Every team Tom Banton has played for on Cricsheet\'s scorecards: county, country and franchises. Youth and second XI sides aren\'t covered.";')
rep('finish("A perfect innings. Mullaney hands you your county cap.")', 'finish("A perfect innings. Banton hands you your county cap.")')
rep("""const BANDS=[[75,"res-hundred.png","Bat raised to the dressing room. That's a hundred.","Mullaney raising his bat for a hundred"],
             [50,"res-callme.png","A tidy knock. The skipper wants you in the side.","Mullaney doing a call-me gesture in Trent Rockets kit"],
             [25,"res-young.png","Still a young pro. Back to the nets.","A young Mullaney in a Notts headshot"],
             [0,"res-stern.png","The skipper is not impressed.","Mullaney looking stern in a Notts cap"]];""",
    """const BANDS=[[75,"res-hundred.jpg","Bat and helmet raised to the crowd. That's a hundred.","Tom Banton raising his bat and helmet to the crowd"],
             [50,"res-callme.jpg","A tidy knock. Banton wants you in the side.","Tom Banton pointing in Somerset kit"],
             [25,"res-young.jpg","Cheeky, but not quite there. Back to the nets.","Tom Banton in England kit with his tongue out"],
             [0,"res-stern.jpg","Banton walks off, unimpressed.","Tom Banton walking off in England kit"]];""")
rep('return `<div class="result" tabindex="-1"><img src="img/res-stern.png" alt="Mullaney looking stern">', 'return `<div class="result" tabindex="-1"><img src="img/res-stern.jpg" alt="Tom Banton walking off">')
rep('<div class="verdict">The skipper is not impressed.</div><div class="ptsline">No career points today</div>', '<div class="verdict">Banton walks off, unimpressed.</div><div class="ptsline">No career points today</div>')

# ---------- Super Over ----------
rep("const gens=[genMostTogether,genMatePos,genMatePos,genPos,genPos,genBunny,genNemesis,genRunsVs,genWktsVs,genTopScore,genMate,genBestRuns,genBestWkts];",
    "const gens=[genMostTogether,genMatePos,genMatePos,genNemesis,genRunsVs,genTopScore,genMate,genBestRuns];   /* he rarely bowls, so no wicket questions */")
rep('const vs=m=>`${m.t==="Nottinghamshire"?"Notts":m.t} v ${m.o}, ${fmtD(m.d)} (${m.c})`;', 'const vs=m=>`${m.t} v ${m.o}, ${fmtD(m.d)} (${m.c})`;')
rep('const inSzn=s=>s==="all"?"across his career (2014 to 2023)":`in ${s}`;', 'const inSzn=s=>s==="all"?`for Somerset and England (${SPAN})`:`in ${s}`;')

# ---------- career mode ----------
region("const RANKS=", "function renderCareer(){", """const RANKS=[[0,"Net Session","ball"],[70,"Second XI","stumps"],[220,"First-team Debutant","bat"],[450,"Capped Player","cap"],[790,"England Call-up","badge"],[1000,"Taunton Legend","trophy"]];
const rankOf=p=>[...RANKS].reverse().find(r=>p>=r[0]);
/* Milestones, all from Cricsheet scorecards; each links to its Cricinfo scorecard */
const MIL=[
 [0,"16 Jul 2017","Somerset debut","T20 Blast debut against Middlesex at Uxbridge.",ci("1068327")],
 [10,"18 May 2018","List A debut","One-Day Cup debut against Surrey.",ci("1127767")],
 [25,"18 Sep 2018","First-class debut","County Championship debut against Surrey.",ci("1127667")],
 [45,"10 May 2019","Maiden List A hundred","112 against Worcestershire at New Road.",ci("1167121")],
 [70,"25 May 2019","One-Day Cup winners","Scores 69 in the final at Lord's as Somerset beat Hampshire.",ci("1167125")],
 [100,"10 Aug 2019","Maiden T20 hundred","100 off 52 balls against Kent at Taunton.",ci("1167198")],
 [135,"5 Nov 2019","England debut","T20 international debut against New Zealand.",ci("1187667")],
 [175,"17 Dec 2019","Big Bash debut","First game for Brisbane Heat.",ci("1195573")],
 [220,"4 Feb 2020","ODI debut","One-day international debut against South Africa.",ci("1185310")],
 [270,"4 Aug 2020","First England fifty","58 against Ireland at Southampton.",ci("1198249")],
 [325,"12 Oct 2020","IPL debut","First game for Kolkata Knight Riders.",ci("1216540")],
 [385,"28 Jun 2021","T20 career best","107 not out against Kent.",ci("1250315")],
 [450,"24 Jul 2021","The Hundred","Debut for Welsh Fire against Northern Superchargers.",ci("1252669")],
 [520,"25 Jul 2022","Maiden first-class hundred","126 against Essex at Chelmsford.",ci("1297758")],
 [600,"15 Jul 2023","T20 Blast champions","Somerset beat Essex in the final at Edgbaston.",ci("1347700")],
 [690,"Apr 2025","371 at Taunton","His first-class career best, against Worcestershire in the County Championship.",ci("1461826")],
 [790,"Feb to Mar 2026","T20 World Cup","Eight matches for England, through to the semi-final against India in Mumbai.",ci("1512772")],
 [880,"27 Sep 2026","First England hundred","126 against Sri Lanka at The Oval.",ci("1496590")],
 [1000,"24 Nov 2026","5,000 T20 runs","Passes 5,000 T20 runs on Cricsheet's records (not counting The Hundred), against Australia at Carrara.",ci("1528707")],
];
""")
rep('<img class="mugshot" src="img/tb-headshot.jpg" alt="Steven Mullaney">', '<img class="mugshot" src="img/tb-headshot.jpg" alt="Tom Banton">')
rep('"Career complete. Off to the coaching staff."', '"Career complete. A Taunton legend."')
rep("Mulldle, Six Degrees, The Missing Link, A Day in the Life and Better Than Mull? are daily and add points every day.",
    "Bantle, Six Degrees, The Missing Link and Better Than Banton? are daily and add points every day.")

# ---------- Bantle ----------
region("/* ===== MULLDLE ===== */", "function renderMulldle(){", r"""/* ===== BANTLE (guess the teammate) ===== */
const OTHER=window.MULLDLE||{};
const MATES=(()=>{const m=new Map();
  MS.forEach(x=>x.xi.forEach(p=>{if(!m.has(p))m.set(p,{p,years:[],games:0,pos:[]});const o=m.get(p);
    o.years.push(+x.d.slice(0,4));o.games++;if(x.tp[p])o.pos.push(x.tp[p])}));
  return [...m.values()].map(o=>({p:o.p,first:Math.min(...o.years),last:Math.max(...o.years),games:o.games,
    pos:o.pos.length?+mode(o.pos)[0]:null,teams:OTHER[PL[o.p][2]]||[]}))
    .sort((a,b)=>name(a.p).localeCompare(name(b.p)))})();
const mateBy=new Map(MATES.map(o=>[o.p,o]));
const londonDate=()=>new Date().toLocaleDateString("en-CA",{timeZone:"Europe/London"});
const LAUNCH="2026-12-19";   /* puzzle #1 */
const dayNo=d=>Math.round((Date.parse(d+"T12:00:00Z")-Date.parse(LAUNCH+"T12:00:00Z"))/86400000)+1;
function mulberry(a){return()=>{a|=0;a=a+0x6D2B79F5|0;let t=Math.imul(a^a>>>15,1|a);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296}}
/* Every Somerset and England teammate, no minimum number of games */
const POOL=(()=>{const pool=MATES.map(o=>o.p).sort((a,b)=>a-b);const r=mulberry(2017);
  for(let i=pool.length-1;i>0;i--){const j=Math.floor(r()*(i+1));[pool[i],pool[j]]=[pool[j],pool[i]]}return pool})();
const MAXG=6;
function mulldleAnswer(d){const n=dayNo(d);return POOL[((n%POOL.length)+POOL.length)%POOL.length]}
/* International cricket: a national side among the player's other teams (from Cricsheet) */
const MD_NATS=new Set(["England","Australia","India","South Africa","New Zealand","Pakistan","Sri Lanka","West Indies","Bangladesh","Afghanistan","Zimbabwe","Ireland","Scotland","Netherlands","Namibia","Canada","Kenya","United States of America","Bermuda","United Arab Emirates","Hong Kong","Nepal","Oman","Papua New Guinea","Italy","Denmark","Germany","Jersey","Guernsey","Uganda","Singapore","Malaysia","Nigeria"]);
const isIntl=p=>(OTHER[PL[p][2]]||[]).some(t=>MD_NATS.has(t));
function cmpNum(g,a,near){return g===a?"g":Math.abs(g-a)<=near?"y":"x"}
const arrow=(g,a)=>g===a?"":g<a?" ▲":" ▼";
function compare(gp,ap){const g=mateBy.get(gp),a=mateBy.get(ap);
  return [
    {k:cmpNum(g.first,a.first,1),v:g.first+arrow(g.first,a.first)},
    {k:cmpNum(g.last,a.last,1),v:g.last+arrow(g.last,a.last)},
    {k:cmpNum(g.games,a.games,3),v:g.games+arrow(g.games,a.games)},
    {k:g.pos==null||a.pos==null?(g.pos===a.pos?"g":"x"):cmpNum(g.pos,a.pos,1),v:g.pos?("No."+g.pos+(a.pos?arrow(a.pos,g.pos):"")):"–"},  /* batting order: ▲ = answer bats higher up (smaller number) */
    {k:isIntl(gp)===isIntl(ap)?"g":"x",v:isIntl(gp)?"Yes":"No"}];
}
""")
rep("  const v2=isV2(d);\n", "")
region("   ${v2?`<p class=\"note\">Today's mystery player played alongside Mullaney", "   ${over?\"\":",
       """   <p class="note">Today's mystery player has played alongside Tom Banton for Somerset or England since 2017. Guess any of his teammates and the clues tell you how close you are. <b>Green</b> is a match, <b>yellow</b> is close, and ▲ ▼ show whether the answer is higher or lower. For batting position, ▲ means the answer bats higher up the order. International shows whether he has played international cricket.</p>
""")
rep("""${v2?"<th>Batting average</th><th>Bowling average</th><th>First-class games</th><th>Age</th><th>International</th>":"<th>First season together</th><th>Last season together</th><th>Games together</th><th>Usual position</th>"}""",
    """<th>First season together</th><th>Last season together</th><th>Games together</th><th>Usual position</th><th>International</th>""")
rep("""<td colspan="${v2?6:5}" class="empty">No guesses yet. Start with someone you remember from the Notts dressing room.</td>""",
    """<td colspan="6" class="empty">No guesses yet. Start with someone you remember from the Taunton dressing room.</td>""")
rep("<h2>Mulldle #${dayNo(d)}</h2>", "<h2>Bantle #${dayNo(d)}</h2>")
rep('.replace("Final score",`Mulldle #${dayNo(d)}`)', '.replace("Final score",`Bantle #${dayNo(d)}`)')
rep("return `Mulldle #${dayNo(d)} ", "return `Bantle #${dayNo(d)} ")

# ---------- Six Degrees / Missing Link ----------
rep('const M=j.players.findIndex(p=>p[0]==="Steven Mullaney");', 'const M=j.players.findIndex(p=>p[0]==="Tom Banton");')
region("/* Back-pay:", "function loadLink(){", "")
rep("  backpayLink();if(!LINK||LINK.date!==londonDate())loadLink();drawLink()}", "  if(!LINK||LINK.date!==londonDate())loadLink();drawLink()}")

# ---------- remove A Day in the Life ----------
region("/* ===== A DAY IN THE LIFE (daily) ===== */", "/* ===== BETTER THAN MULL? (daily) ===== */", "")
rep('const TABS=["middle","wordle","six","link","day","avg","career","book"];', 'const TABS=["middle","wordle","six","link","avg","career","book"];')
rep('if(b.dataset.tab==="day")renderDay();', "")

# ---------- Better Than Banton? ----------
region("/* ===== BETTER THAN MULL? (daily) ===== */", "/* ===== CERTIFICATES ===== */", r"""/* ===== BETTER THAN BANTON? (daily) ===== */
/* T20 batting averages (runs per dismissal) over every T20 match on Cricsheet, not counting The Hundred.
   The pool is everyone who has played with or against Banton in T20 cricket, with 20+ innings and 10+ dismissals. */
const AV=window.AVGS||{banton:null,players:[]};
const AVN=10;
function avgQuestions(d){const B=AV.banton;if(!B)return [];
  const pool=AV.players.filter(p=>p.bat!==B.bat);
  const r=mulberry(dayNo(d)*7919+11),used=new Set(),qs=[];let guard=0;
  while(qs.length<AVN&&guard++<1000){const p=pool[Math.floor(r()*pool.length)];if(!used.has(p.ci)){used.add(p.ci);qs.push({p,bantonBetter:B.bat>p.bat})}}
  return qs}
function renderAvg(){const box=$("#avgame"),B=AV.banton;
  if(!B){box.innerHTML=`<p class="note">Averages aren't available right now.</p>`;return}
  const d=londonDate(),qs=avgQuestions(d),all=store.get("avg_daily",{}),st=all[d]||{a:[]};
  const i=st.a.length,done=i>=qs.length,score=st.a.filter((x,k)=>x===!qs[k].bantonBetter).length;
  const fig=q=>`${q.p.bat.toFixed(2)} T20 batting average from ${q.p.inns} innings`;
  let last="";
  if(i>0){const q=qs[i-1],right=st.a[i-1]===!q.bantonBetter;
    last=`<div class="avreveal ${right?"ok":"no"}">
      ${q.bantonBetter?`<img src="img/tb-celeb.jpg" alt="Tom Banton celebrating">`:""}
      <div><div class="lbl2">${right?"Correct":"Wrong"} · ball ${i}</div>
      <p><b>${esc(q.p.name)}</b>: ${esc(fig(q))}.</p>
      <p>${q.bantonBetter?`<b>Banton's better. Only Banton fans knew.</b>`:`${esc(q.p.name.split(" ").pop())} has the better T20 batting average.`}</p></div></div>`}
  const pips=qs.map((q,k)=>`<span class="ballpip ${k<i?(st.a[k]===!q.bantonBetter?"y":"n"):""}"></span>`).join("");
  box.innerHTML=`<div class="sec-head"><h2>Better Than Banton? #${dayNo(d)}</h2><span class="qprog">Ten new players at midnight (UK)</span></div>
   <p class="note">Is each player's T20 batting average better or worse than Tom Banton's? Averages are runs per dismissal across every T20 match on Cricsheet (internationals, counties and franchise leagues, not The Hundred), up to ${esc(fmtD(B.date))}.</p>
   <div class="mullbench"><div><span class="lbl2">Banton's T20 batting average</span><b>${B.bat.toFixed(2)}</b></div><div><span class="lbl2">T20 runs</span><b>${B.runs.toLocaleString("en-GB")}</b></div><small>${B.inns} innings</small></div>
   <section class="panel">
    <div class="qprog">${pips}</div>
    ${last}
    ${done?`<div id="avres"></div>`:`<div class="q">${esc(qs[i].p.name)}${qs[i].p.team?` <span class="sub2">(${esc(qs[i].p.team)})</span>`:""}: is his T20 batting average better or worse than Banton's ${B.bat.toFixed(2)}?</div>
     <div class="opts"><button class="opt" id="avbetter">Better than Banton</button><button class="opt" id="avworse">Worse than Banton</button></div>`}
   </section>`;
  if(!done){const ans=v=>{st.a.push(v);all[d]=st;store.set("avg_daily",all);renderAvg()};
    $("#avbetter").onclick=()=>ans(true);$("#avworse").onclick=()=>ans(false);return}
  const host=$("#avres");host.innerHTML=resultHTML(score,qs.length,"Copy result for the group chat");
  const r=host.querySelector(".result");r.querySelector(".lbl").textContent=`Better Than Banton? #${dayNo(d)}`;
  r.querySelector(".verdict").insertAdjacentHTML("afterend",ptsLine(award("avg:"+d,Math.ceil(score/2))));sendPlay("avg",d,null,score);
  r.querySelector(".respick").remove();
  const share=`Better Than Banton? #${dayNo(d)} ${score}/${qs.length}\n${qs.map((q,k)=>st.a[k]===!q.bantonBetter?"🟩":"🟥").join("")}\n${SITE_URL}`;
  const ag=r.querySelector(".resagain");ag.onclick=()=>copyText(share,ag);
}

""")

# ---------- certificates ----------
rep('const G="#00573f",GOLD="#f2b705",INK="#0d2a1d",PAPER="#fbf8ee";', 'const G="#151515",GOLD="#e8338a",INK="#1b1417",PAPER="#fbf8f9";')
rep('x.fillText("MULLANEY\'S ACADEMY",800,120);', 'x.fillText("BANTON\'S ACADEMY",800,120);')
rep('x.fillText("(UN)OFFICIAL FAN CLUB  ·  TRENT BRIDGE END",800,168);', 'x.fillText("(UN)OFFICIAL FAN CLUB  ·  TAUNTON",800,168);')
rep('x.fillText("S. Mullaney",1230,975);', 'x.fillText("T. Banton",1230,975);')
rep('x.fillText("THE SKIPPER",1230,1022);', 'x.fillText("SOMERSET & ENGLAND",1230,1022);')
rep('const SEAL=[["IF YOU",-26],["CAN\'T STAND",0],["THE HEAT…",26]];', 'const SEAL=[["ONLY",-26],["BANTON",0],["FANS",26]];')
rep('const fname=`mullaney-${', 'const fname=`banton-${')
rep('title:"Mullaney\'s Academy certificate"', 'title:"Banton\'s Academy certificate"')

# ---------- counter off, generic wording ----------
rep('const COUNTER_URL="https://mullaney-counter.jtwareing.workers.dev";', 'const COUNTER_URL="";')
s = s.replace("img/res-callme.png", "img/res-callme.jpg").replace("img/res-hundred.png", "img/res-hundred.jpg").replace("img/res-young.png", "img/res-young.jpg").replace("img/res-stern.png", "img/res-stern.jpg")
s = s.replace('"res-callme.png"', '"res-callme.jpg"').replace('"res-hundred.png"', '"res-hundred.jpg"').replace('"res-young.png"', '"res-young.jpg"').replace('"res-stern.png"', '"res-stern.jpg"')
code_start = s.index("<script>\n(function(){")
head, code = s[:code_start], s[code_start:]
for a, b in [("Steven Mullaney", "Tom Banton"), ("Mullaney's", "Banton's"), ("Mullaney", "Banton"), ("mullaney", "banton")]:
    code = code.replace(a, b) if a != "mullaney" else re.sub(r"(?<![\w.])mullaney(?=[ -])", "banton", code)
s = head + code
open(SP + "/ob/index.html", "w", encoding="utf-8", newline="").write(s)
left = [(m.start(), s[max(0, m.start() - 60):m.end() + 40].replace("\n", " ")) for m in re.finditer(r"Mull|Notts|Nottingham|Trent Bridge|skipper|Skipper|2014|2023", s[code_start:])]
print("leftovers", len(left))
for _, t in left[:80]: print("  ", t)
s = open(SP + "/ob/index.html", encoding="utf-8").read()
rep('<option value="all">All seasons (2014 to 2023)</option>`;', '<option value="all">All seasons (${SPAN})</option>`;')
rep('seasonSel.value=store.get("mk_season","2022");', 'seasonSel.value=store.get("mk_season",seasons[seasons.length-1]);')
open(SP + "/ob/index.html", "w", encoding="utf-8", newline="").write(s)
print("season fixes ok")
s = open(SP + "/ob/index.html", encoding="utf-8").read()
s = s.replace("A fan-run quiz club for the Tom Banton faithful. Every answer comes straight off a real scorecard, so if you get one wrong, it's plumb.</p>", "A fan-run quiz club for the Tom Banton faithful.</p>")
open(SP + "/ob/index.html", "w", encoding="utf-8", newline="").write(s)
