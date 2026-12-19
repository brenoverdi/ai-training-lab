import unittest
from datetime import datetime, timezone
from unittest.mock import patch

from app.main import build
from app.services.catalog import normalize, refresh

NOW = datetime(2026, 12, 19, 12, tzinfo=timezone.utc)


class CollectionTest(unittest.TestCase):
    def test_part_time_brazil_in_non_ai_role(self):
        source = "https://jobs.ashbyhq.com/clera/123"
        row = dict(title="Backend developer", location="Brazil", jobUrl=source,
                   isRemote=True, employmentType="PartTime", descriptionPlain="15 hours per week")
        vacancy = normalize("clera", row)
        self.assertEqual(vacancy["track"], "part-time")
        self.assertEqual(vacancy["schedule"], "15 hours per week")
        row.update(employmentType="FullTime")
        self.assertIsNone(normalize("clera", row))
        row.update(employmentType="PartTime", location="Germany")
        self.assertIsNone(normalize("clera", row))

    def test_expired_removed_and_recent_duplicate_preferred(self):
        row = dict(name="Painel", title="Avaliação", area="Global",
                   url="https://jobs.lever.co/painel/123")
        old = dict(name="Antigo", url=row["url"], checked="2026-12-15T12:00:00+00:00",
                   total=1, items=[row], error="TimeoutError")
        live = dict(old, checked=NOW.isoformat(), error="", total=2, items=[
            row, dict(row, url="https://jobs.lever.co/painel/456", end="2026-12-18T12:00:00Z")
        ])
        jobs = build({"old": old, "live": live}, NOW)["jobs"]
        self.assertEqual(len(jobs), 1)
        self.assertEqual(jobs[0]["status"], "listed")
        self.assertEqual(jobs[0]["eligibility"], "global")
        self.assertEqual(build({"old": old}, NOW)["jobs"][0]["status"], "stale")

    @patch("app.services.catalog.get", side_effect=TimeoutError)
    def test_failed_feed_retains_last_snapshot(self, _get):
        old = dict(name="RWS", url="https://jobs.lever.co/rws", checked=NOW.isoformat(),
                   total=1, items=[{}])
        latest = refresh({"rws": old}, NOW.isoformat())
        self.assertEqual(latest["rws"]["items"], old["items"])
        self.assertEqual(latest["rws"]["error"], "TimeoutError")
