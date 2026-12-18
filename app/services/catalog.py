import html, re
from datetime import datetime, timezone
from urllib.parse import urlparse
from app.clients.boards import BOARDS, get, cf

NAMES=dict(agency="Meridial",weloglobal="Welo Data",rws="RWS",mindy="Mindy",
           tsmg="TSMG",appen="Appen",g2i="G2i",terac="Terac",mercor="Mercor")
NAMES["anyone-ai"]="Anyone AI"
HOSTS={"jobs.telusdigital.com","jobs.lever.co","jobs.ashbyhq.com","job-boards.eu.greenhouse.io","job-boards.greenhouse.io","boards.greenhouse.io",
       "www.alignerr.com","dataforcecommunity.transperfect.com","www.micro1.ai","www.prolific.com","mindrift.ai"}
def safe(url):
    u=urlparse(url)
    return u.scheme=="https" and u.netloc in HOSTS and "\\" not in url

def clean(s):
    return " ".join(re.sub("<[^>]+>"," ",html.unescape(s or "")).split())

def wage(s):
    s=re.sub("[‐‑–—−]","-",s)
    m=re.search(r"(?<![A-Z])\$\s*(\d+(?:\.\d+)?)(?:\s*(?:-?\s*to\s*-?|-)\s*\$?\s*(\d+(?:\.\d+)?))?\s*(?:per\s*hour|/\s*(?:hour|hr)s?)\b",s,re.I)
    if not m:return ""
    return ("Até " if re.search("up to *$",s[:m.start()],re.I) else "")+"$"+m[1]+("–"+m[2] if m[2] else "")+"/h"

def normalize(key,r):
    title=clean(r.get("text") or r["title"])
    loc=r.get("location") or r.get("categories",{}).get("location","")
    if isinstance(loc,dict):loc=loc["name"]
    url=r.get("jobUrl") or r.get("hostedUrl") or r["absolute_url"]
    if not safe(url) or not r.get("isListed",True):return
    end=r.get("application_deadline")
    if end and datetime.fromisoformat(end.replace("Z","+00:00")).timestamp()<=datetime.now(timezone.utc).timestamp():return
    body=clean(" ".join([r.get(k) or "" for k in ("content","descriptionPlain","additionalPlain")]+
                        [v.get("content","") for v in r.get("lists",[])]))
    br=r.get("country")=="BR" or re.search(r"brazil|brasil|são paulo",loc,re.I)
    world=re.search("world ?wide|global remote",loc,re.I) or (loc=="Remote" and re.search("worldwide",body[:400],re.I))
    if not (br or world) or r.get("country") not in ("BR",None,""):return
    if key!="agency" and str(r.get("workplaceType")).lower()!="remote" and not r.get("isRemote"):return
    if key not in ("agency","anyone-ai") and not re.search(r"\bAI\b|transcri|annotat|quality rater|evaluat|video (?:data )?collect|subject matter|translation reviewer|linguist|quality coordinator",title,re.I):return
    title=re.sub(r"\s*[-–—]\s*Freelance AI Trainer.*","",title,flags=re.I)
    cat=2 if re.search("first.person|egocentric",title,re.I) else int(bool(re.search(
        "language|transcri|quality|evaluator|subject matter|translation|dialect|linguist|annotation|voice|audio|writer|rater",title,re.I)))
    pay=wage(clean((r.get("compensation") or {}).get("compensationTierSummary"))+" "+body)
    if "approximately" in body.lower() and pay:pay="≈ "+pay
    if pay and re.search(r"up to \d+ USD",body,re.I):pay="Até "+pay
    req=re.search(r"(?:requirements|qualifications|what you bring|you should have|ideal candidate|who you are|you have|you are|you must)[: ]+(.{30,180})",body,re.I)
    note=(req[0] if req else body[:175]).rsplit(" ",1)[0]+"…"
    return dict(name=NAMES[key],title=title,url=url,area="Brasil" if br else "Global",loc=loc,
                cat=cat,pay=pay,note=note,end=end or "")

def fetch(key,now):
    _,url=BOARDS[key]
    raw=get(url)
    rows=raw if isinstance(raw,list) else raw["jobs"]
    if not isinstance(rows,list):raise ValueError("resposta inválida")
    jobs={}
    for row in rows:
        job=normalize(key,row)
        if job:jobs.setdefault((job["title"].casefold(),job["area"]),job)
    return dict(name=NAMES[key],url=url,checked=now,total=len(rows),items=list(jobs.values()))

def refresh(old,now):
    def one(key):
        try:return key,fetch(key,now)
        except Exception as exc:
            last=old.get(key,dict(name=NAMES[key],url=BOARDS[key][1],checked="",total=0,items=[]))
            return key,dict(last,error=type(exc).__name__)
    with cf.ThreadPoolExecutor(5) as pool:return dict(pool.map(one,BOARDS))

def assemble(boards,manual,now):
    jobs={}
    sources=[]
    for board in boards.values():
        sources.append({**{k:v for k,v in board.items() if k!="items"},"kept":len(board["items"])})
        for row in board["items"]:
            jobs[row["url"]]=dict(row,checked=board["checked"],error=board.get("error",""))
    for item in manual:
        url=item["url"]
        if not safe(url):raise ValueError(url)
        if item.get("patch"):
            if url not in jobs:continue
            jobs[url].update({k:item[k] for k in ("title","note","rank")})
        else:jobs[url]=item.copy()
    for row in jobs.values():
        age=datetime.fromisoformat(now)-datetime.fromisoformat(row["checked"])
        row["stale"]=bool(row.get("error")) or age.total_seconds()>48*3600
    rows=sorted(jobs.values(),key=lambda j:(j["stale"],j.get("rank",99),j["area"]!="Brasil",not j["pay"],j["title"]))
    for cat,limit in enumerate([4,2,2]):
        group=[j for j in rows if j["cat"]==cat and not j["stale"] and j["area"]=="Brasil" and not j.get("pool")]
        for job in group[:limit]:job["pick"]=True
    return dict(time=now,sources=sources,jobs=rows)
