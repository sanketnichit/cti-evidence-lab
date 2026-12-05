import unittest

from examples.unit42_holdout import parse_feed, select_posts


class Unit42SamplingTests(unittest.TestCase):
    def test_timezone_equivalent_cutoff_uses_guid_order(self):
        dated_items = (
            ("c", "Mon, 01 Jun 2026 11:30:00 +0200"),
            ("d", "Mon, 01 Jun 2026 12:00:00 +0000"),
            ("b", "Mon, 01 Jun 2026 09:30:00 +0000"),
            ("e", "Mon, 01 Jun 2026 11:00:00 +0000"),
            ("a", "Mon, 01 Jun 2026 08:30:00 -0100"),
        )
        xml = "<rss><channel>" + "".join(
            f"<item><guid>{guid}</guid><title>{guid}</title>"
            f"<link>https://example.invalid/{guid}</link><pubDate>{date}</pubDate></item>"
            for guid, date in dated_items
        ) + "</channel></rss>"
        self.assertEqual(select_posts(parse_feed(xml.encode())), ["d", "e", "a", "b"])
