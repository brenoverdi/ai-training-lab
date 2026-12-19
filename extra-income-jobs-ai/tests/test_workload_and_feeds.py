import unittest
from datetime import datetime, timezone
from unittest.mock import patch

from app.clients.alerts import canonical, collect, from_message
from app.clients.jobicy import fetch, normalize
from app.main import build
from app.services.catalog import clean
from app.services.schedules import classify

NOW = datetime(2026, 12, 19, 12, tzinfo=timezone.utc)


class WorkloadTest(unittest.TestCase):
    def test_exact_jobicy_repost_prefers_verified_direct_listing(self):
        row = dict(name="Welo Data", title="English > Portuguese Lyric Reviewer", area="Brasil",
                   url="https://jobs.lever.co/weloglobal/123")
        reshare = dict(row, name="Welo Global", via="Jobicy", url="https://jobicy.com/jobs/123-review")
        board = dict(name="Example", url="https://jobicy.com/api/jobs", checked=NOW.isoformat(),
                     total=2, items=[row, reshare])
        jobs = build({"example": board}, NOW)["jobs"]
        self.assertEqual([job["source"] for job in jobs], [row["url"]])

    def test_inclusion_uses_weekly_upper_bound(self):
        examples = [
            ("15 a 20 horas semanais", ("up_to_20", 20)),
            ("8–20 h/week", ("up_to_20", 20)),
            ("15 to 25 hours per week", ("above_20", 25)),
            ("At least 10 hours per week", ("uncertain", None)),
            ("More than 20 hours per week", ("above_20", None)),
            ("Up to 20 hrs/week", ("up_to_20", 20)),
            ("About 20 hours per week", ("uncertain", None)),
            ("Work 4 hours per day", ("uncertain", None)),
            ("Part-time role", ("uncertain", None)),
            ("Fixed-price project", ("per_project", None)),
            ("100% remote, full-time role", ("full_time", None)),
        ]
        for value, expected in examples:
            with self.subTest(value=value):
                self.assertEqual(classify(value)[:2], expected)

    def test_jobicy_rejects_full_time_in_contract_description(self):
        row = dict(id=1, jobTitle="Full Stack Developer", companyName="Demo",
                   url="https://jobicy.com/jobs/1-demo", jobGeo="Brazil", jobType=["Contract"],
                   jobDescription="100% remote, full-time role")
        self.assertIsNone(normalize(row, clean, NOW.isoformat()))
        row.update(jobDescription="Flexible contract, 15 to 20 hours per week")
        vacancy = normalize(row, clean, NOW.isoformat())
        self.assertEqual((vacancy["workload"], vacancy["hoursMax"]), ("up_to_20", 20))

    @patch("app.clients.jobicy.get")
    def test_rolling_window_is_distinct_from_closure(self, get):
        get.side_effect = [
            {"jobs": [], "hasMore": True, "nextCursor": "next"},
            {"jobs": [], "hasMore": False},
            {"jobs": [{"id": 1, "status": "active"}, {"id": 2, "status": "closed"},
                      {"id": 3, "status": "unknown"}]}
        ]
        previous = {"items": [{"externalId": str(n), "checkedAt": "2026-12-15T00:00:00+00:00"}
                              for n in (1, 2, 3)]}
        result = fetch(previous, NOW.isoformat(), clean)["items"]
        self.assertEqual([x["externalId"] for x in result], ["1", "3"])
        self.assertEqual(result[0]["checkedAt"], NOW.isoformat())
        self.assertTrue(result[1]["sourcePending"])
        self.assertIn("cursor=next", get.call_args_list[1].args[0])


class AlertsTest(unittest.TestCase):
    def test_all_supported_sources_drop_tracking_and_private_text(self):
        urls = [
            "https://br.linkedin.com/comm/jobs/view/backend-123456789?trk=private",
            "https://www.workana.com/en/job/software-dev?tracking=private",
            "https://www.upwork.com/freelance-jobs/apply/Python_~123456789/?ref=private",
            "https://www.99freelas.com.br/project/software-development-123?fs=t"
        ]
        body = "To: person@example.com\r\n\r\n" + "\r\n".join(urls)
        rows = list(from_message(body.encode(), NOW))
        self.assertEqual([key for key, _ in rows], ["linkedin", "workana", "upwork", "99freelas"])
        for _, row in rows:
            self.assertNotIn("?", row["url"])
            self.assertNotIn("private", str(row))
            self.assertNotIn("person@example.com", str(row))
            self.assertEqual(row["status"], "pending")
        self.assertIsNone(canonical("https://linkedin.com.example.org/jobs/view/123456789"))

    @patch("app.clients.alerts.read_mailbox")
    def test_pages_without_opt_in_does_not_read_or_expose_cached_alerts(self, mailbox):
        boards = collect({"alerts:linkedin": {"items": [{"url": "private"}]}}, NOW, enabled=False)
        mailbox.assert_not_called()
        self.assertEqual(boards["alerts:linkedin"]["items"], [])
