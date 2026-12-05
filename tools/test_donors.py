"""Donor and manual sponsor regressions: python -m unittest discover -s tools."""
import unittest
from unittest.mock import patch

import donors


class SponsorTests(unittest.TestCase):
    def test_config_keeps_cash_settings_and_partners_separate(self):
        config = {
            "sponsors": {"Cash donor": {"tier": "Builder"}},
            "partners": [{"name": "Intech"}],
        }
        with patch.object(donors, "_load_config", return_value=config):
            self.assertEqual(donors.load_config(), config["sponsors"])
            self.assertEqual(donors.load_partners(), config["partners"])

    def test_missing_or_malformed_lists_are_empty(self):
        for config in ({}, {"sponsors": [], "partners": {}}):
            with self.subTest(config=config):
                with patch.object(donors, "_load_config", return_value=config):
                    self.assertEqual(donors.load_config(), {})
                    self.assertEqual(donors.load_partners(), [])

    def test_unreadable_or_invalid_config_is_empty(self):
        for error in (OSError("missing"), ValueError("invalid JSON")):
            with patch("pathlib.Path.read_text", side_effect=error):
                self.assertEqual(donors._load_config(), {})
        with patch("pathlib.Path.read_text", return_value="[]"):
            self.assertEqual(donors._load_config(), {})

    def test_partner_needs_no_cash_gift_or_tier(self):
        markup = donors.render_partners(
            [{"name": "Intech Machine", "logo": "assets/intech.webp"}]
        )
        self.assertIn('class="partner-card"', markup)
        self.assertIn('class="partner-name">Intech Machine</span>', markup)
        self.assertIn('class="partner-media partner-media--light"', markup)
        self.assertNotIn("$", markup)
        self.assertNotIn("Supporter", markup)
        self.assertNotIn("data-donor-list", markup)

    def test_partner_accepts_a_display_name_note_and_dark_plaque(self):
        markup = donors.render_partners(
            [
                {
                    "name": "Intech",
                    "display": "Intech Machine",
                    "note": "Custom machinery builders",
                    "theme": "dark",
                    "logo": "assets/intech.webp",
                }
            ]
        )
        self.assertIn('class="partner-name">Intech Machine</span>', markup)
        self.assertIn('class="partner-note">Custom machinery builders</span>', markup)
        self.assertIn("partner-media--dark", markup)
        self.assertNotIn("partner-media--light", markup)

    def test_partner_without_logo_uses_a_text_mark(self):
        markup = donors.render_partners([{"name": "Intech"}])
        self.assertIn("partner-media--text", markup)
        self.assertNotIn("<img", markup)

    def test_invalid_hidden_or_unnamed_partners_do_not_render(self):
        self.assertEqual(
            donors.render_partners(
                [None, "invalid", {}, {"name": " "}, {"name": "Hidden", "hide": True}]
            ),
            "",
        )

    def test_partner_name_and_attributes_are_escaped(self):
        markup = donors.render_partners(
            [
                {
                    "name": 'Shop <&>"',
                    "logo": 'assets/logo".png',
                    "url": 'https://example.com/?a="&b=1',
                    "note": 'Note <&>"',
                    "theme": '"><script>',
                }
            ]
        )
        self.assertIn("Shop &lt;&amp;&gt;&quot;", markup)
        self.assertIn("Note &lt;&amp;&gt;&quot;", markup)
        self.assertIn('src="assets/logo&quot;.png"', markup)
        self.assertIn('href="https://example.com/?a=&quot;&amp;b=1"', markup)
        self.assertIn('rel="noopener sponsored"', markup)
        self.assertIn("partner-media--light", markup)
        self.assertNotIn("<script>", markup)

    def test_cash_aggregation_is_unchanged(self):
        levels = [
            {"slug": "friend", "label": "Friend", "min": 0},
            {"slug": "supporter", "label": "Supporter", "min": 100},
        ]
        gifts = [
            {"amount_cents": 5000, "donor": {"name": "Cash donor"}},
            {"amount_cents": 5000, "donor": {"name": "CASH DONOR"}},
            {"amount_cents": 10000, "donor": {"name": "Refunded"}, "status": "refunded"},
        ]
        rows = donors.aggregate(gifts, {}, levels)
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["cents"], 10000)
        self.assertEqual(rows[0]["tier"]["slug"], "supporter")
        self.assertEqual(donors.aggregate([], {}, levels), [])


if __name__ == "__main__":
    unittest.main()
