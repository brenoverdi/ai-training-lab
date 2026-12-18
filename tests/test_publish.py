import unittest

from app.publish import validate


class Publication(unittest.TestCase):
    def test_partial(self):
        validate({"one": {"error": "TimeoutError"}, "two": {"items": [{}]}})

    def test_no_fresh_jobs(self):
        with self.assertRaises(RuntimeError):
            validate({"one": {"error": "TimeoutError", "items": [{}]}, "two": {"items": []}})
