import argparse,json
from pathlib import Path
from datetime import datetime,timezone
from app.services.catalog import assemble,refresh

ROOT=Path(__file__).resolve().parents[1]
def read(path):
    return (ROOT/path).read_text(encoding="utf-8-sig")
def write(path,s):
    dest=ROOT/path
    tmp=dest.with_suffix(".tmp")
    tmp.write_text(s,encoding="utf8")
    tmp.replace(dest)
def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--offline",action="store_true")
    args=parser.parse_args()
    now=datetime.now(timezone.utc).isoformat(timespec="seconds")
    path="data/boards.json"
    old=json.loads(read(path)) if (ROOT/path).exists() else {}
    boards=old if args.offline else refresh(old,now)
    data=assemble(boards,json.loads(read("data/curated.json")),now)
    for s in data["sources"]:print(s["name"],s["total"],s["kept"],s.get("error",""))
    print(len(data["jobs"]),"oportunidades e cadastros")
    page=read("web/template.html").replace("/*CSS*/",read("web/app.css")).replace("/*JS*/",read("web/app.js"))
    page=page.replace("/*DATA*/",json.dumps(data,ensure_ascii=False).replace("<",r"\u003c"))
    if not args.offline:write(path,json.dumps(boards,ensure_ascii=False,indent=2))
    write("index.html",page)
    if any(s.get("error") for s in data["sources"]):raise SystemExit(2)
if __name__=="__main__":main()
