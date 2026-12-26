"""Tests for the activity stats script. Run: python3 -m unittest discover tests"""

import sys
import unittest
import xml.etree.ElementTree as ElementTree
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

import update_activity_stats as stats


class ActivityStatsTest(unittest.TestCase):
    """Checks the counting and the card.

    Author: Peter Hajj
    """

    def test_counts_each_weekday_across_weeks(self) -> None:
        """Days from different weeks add up under the same weekday."""
        weeks = [
            {"contributionDays": [{"weekday": 6, "contributionCount": 2}]},
            {"contributionDays": [{"weekday": 0, "contributionCount": 1}, {"weekday": 6, "contributionCount": 3}]},
        ]
        self.assertEqual(stats.count_by_weekday(weeks), [1, 0, 0, 0, 0, 0, 5])

    def test_card_is_valid_xml_even_without_activity(self) -> None:
        """A year with no contributions still draws a card."""
        ElementTree.fromstring(stats.render_card([0] * 7))
        ElementTree.fromstring(stats.render_card([78, 116, 114, 75, 59, 78, 121]))


if __name__ == "__main__":
    unittest.main()
