import unittest
from unittest.mock import patch, Mock
import updates


class UpdateTests(unittest.TestCase):
    def test_stable_only(self):
        d = dict(tag_name="v0.11", body="notes", prerelease=False, draft=False)
        self.assertEqual(updates.release(d), ("v0.11", "notes"))
        for tag in ("v0.9.9", "v0.10.0"):
            self.assertIsNone(updates.release(dict(d, tag_name=tag)))
        for change in [
            dict(tag_name="https://example.org"),
            dict(tag_name="v1.0/.."),
            dict(tag_name="v2.0-beta"),
            dict(draft=True),
            dict(prerelease=True),
        ]:
            with self.assertRaises(ValueError):
                updates.release(d | change)

    @patch("updates.time.time", return_value=100000)
    def test_schedule(self, _):
        self.assertTrue(updates.due({}))
        self.assertFalse(updates.due({"checked": 99999}))
        self.assertTrue(updates.due({"checked": 13600}))

    def test_notes(self):
        body = "### English\nHello\n### Tiếng Việt\nChào"
        self.assertEqual(updates.notes(body, True), "Chào")
        self.assertEqual(updates.notes(body, False), "Hello")

    @patch("updates.build_opener")
    def test_offline_and_limits(self, opener):
        opener.return_value.open.side_effect = TimeoutError
        with self.assertRaises(TimeoutError):
            updates.fetch()
        opener.return_value.open.side_effect = None
        opener.return_value.open.return_value.__enter__.return_value.read.return_value = (
            b"x" * 262145
        )
        with self.assertRaises(ValueError):
            updates.fetch()
