#!/usr/bin/env python3
"""Negative tests: each rule must fail on a page that breaks it."""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(__file__))
import check_page as c  # noqa: E402

GOOD = ('<meta name="sources-checked" content="2099-01-01">'
        '<button role="tab" aria-controls="p1"></button><div id="p1"></div>'
        "<p>GitHub doesn't redirect a Pages site.</p>" + "<dt>x</dt>" * 10)


class Negative(unittest.TestCase):
    def fails(self, text, name="t.html"):
        return c.check(name, text)

    def test_good_page_passes(self):
        self.assertEqual(self.fails(GOOD.replace("2099-01-01", __import__("datetime").date.today().isoformat())), [])

    def test_email(self):
        self.assertTrue(self.fails(GOOD + "team@example.gov.uk"))

    def test_retired_name(self):
        self.assertTrue(self.fails(GOOD + "OCDO"))

    def test_internal_detail(self):
        self.assertTrue(self.fails(GOOD + "OFFICIAL-SENSITIVE"))

    def test_http(self):
        self.assertTrue(self.fails(GOOD + '<a href="http://x.test">x</a>'))

    def test_missing_panel(self):
        self.assertTrue(self.fails(GOOD + '<button role="tab" aria-controls="nope"></button>'))

    def test_stale_sources(self):
        self.assertTrue(self.fails(GOOD.replace("2099-01-01", "2020-01-01")))

    def test_pages_wording(self):
        self.assertTrue(self.fails(GOOD.replace("doesn't redirect", "redirects")))


if __name__ == "__main__":
    unittest.main()
