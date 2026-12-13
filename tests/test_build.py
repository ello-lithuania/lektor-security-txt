import unittest
from datetime import datetime, timezone

from lektor_security_txt import build_security_txt

NOW = datetime(2026, 1, 1, tzinfo=timezone.utc)


class BuildTest(unittest.TestCase):
    def test_full(self):
        text = build_security_txt(
            {"contact": "a@example.com, https://example.com/c", "preferred_languages": "en, lt"}, NOW
        )
        self.assertEqual(
            text,
            "Contact: mailto:a@example.com\nContact: https://example.com/c\n"
            "Preferred-Languages: en, lt\nExpires: 2026-06-30T00:00:00Z\n",
        )

    def test_no_contact(self):
        self.assertIsNone(build_security_txt({"policy": "https://example.com/p"}, NOW))

    def test_invalid(self):
        for options in (
            {"contact": "http://example.com"},
            {"contact": "a@example.com", "expires_days": "900"},
            {"contact": "a@example.com", "expires_days": "soon"},
            {"contact": "a@example.com", "preferred_languages": "en\nContact: x"},
        ):
            with self.assertRaises(ValueError):
                build_security_txt(options, NOW)


if __name__ == "__main__":
    unittest.main()
