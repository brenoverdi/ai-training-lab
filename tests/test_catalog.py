import unittest
from unittest.mock import patch
from app.services.catalog import safe,assemble,wage,normalize,refresh

NOW="2026-12-18T09:00:00+00:00"

class Catalog(unittest.TestCase):
    def test_pay(self):
        self.assertEqual(wage("$8‑to‑$65 per hour"),"$8–65/h")
        self.assertEqual(wage("up to $14/hr"),"Até $14/h")
        self.assertEqual(wage("$17 per submission"),"")

    def test_scope(self):
        row=dict(text="AI evaluator (Brazil)",hostedUrl="https://jobs.lever.co/x",
                 country="US",workplaceType="remote")
        self.assertIsNone(normalize("rws",row))
        row.update(country="BR")
        self.assertEqual(normalize("rws",row)["area"],"Brasil")
        row.update(application_deadline="2020-01-01T00:00:00Z")
        self.assertIsNone(normalize("rws",row))

    def test_links(self):
        for url in ["javascript:void(0)","https://jobs.lever.co.fake/x","http://jobs.lever.co"]:
            self.assertFalse(safe(url))

    def test_selection(self):
        rows=[dict(title="teste",url=f"https://jobs.lever.co/{i}",cat=i%3,checked=NOW,
                   area="Brasil",pay="",pool=i==0) for i in range(18)]
        data=assemble({},rows+rows,NOW)["jobs"]
        self.assertEqual(len(data),18)
        self.assertEqual([sum(j.get("pick",False) for j in data if j["cat"]==k) for k in range(3)],[4,2,2])
        self.assertFalse(any(j.get("pick") for j in assemble({},rows,"2026-12-21T00:00:00+00:00")["jobs"]))

    @patch("app.services.catalog.get",side_effect=TimeoutError)
    def test_cache(self,_):
        old={"rws":dict(name="RWS",checked=NOW,items=[],total=2)}
        item=refresh(old,"2026-12-19T00:00:00+00:00")["rws"]
        self.assertEqual(item["checked"],NOW)
        self.assertEqual(item["error"],"TimeoutError")
