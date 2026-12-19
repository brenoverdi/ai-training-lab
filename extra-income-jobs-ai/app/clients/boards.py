import json,urllib.request as req,concurrent.futures as cf
from pathlib import Path
BOARDS={}
for kind,keys,addr in [
 ('green','agency','https://boards-api.greenhouse.io/v1/boards/{}/jobs?content=true'),
 ('lever','weloglobal rws mindy tsmg appen','https://api.lever.co/v0/postings/{}?mode=json'),
 ('ash','g2i anyone-ai terac mercor clera','https://api.ashbyhq.com/posting-api/job-board/{}?includeCompensation=true')]:
 for key in keys.split():BOARDS[key]=(kind,addr.format(key))
BOARDS["remotive"]=("remotive","https://remotive.com/api/remote-jobs")
def get(url):
 with req.urlopen(req.Request(url,headers={'User-Agent':'ExtraIncomeJobs/1.0 (public job listings)'}),timeout=20) as r:
  return json.load(r)
