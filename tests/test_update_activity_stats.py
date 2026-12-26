"""Tests for the activity stats script. Run: python3 -m unittest discover tests"""

import sys
import unittest
import xml.etree.ElementTree as ElementTree
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

import update_activity_stats as stats


def make_repo(name: str, **changes) -> dict:
    """Build a repo like the ones GitHub returns."""
    repo = {
        "name": name,
        "url": f"https://github.com/phajj/{name}",
        "description": "A  project ",
        "pushedAt": "2026-12-06T01:59:22Z",
        "isArchived": False,
        "primaryLanguage": {"name": "Java"},
    }
    return repo | changes


class ActivityStatsTest(unittest.TestCase):
    """Checks the counting, the card and the README list.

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

    def test_formats_repo_with_and_without_details(self) -> None:
        """Missing languages and descriptions leave no gaps."""
        link = "- [App](https://github.com/phajj/App)"
        self.assertEqual(stats.format_repo(make_repo("App")), f"{link} (Java, Dec 6, 2026): A project")
        bare = make_repo("App", description=None, primaryLanguage=None)
        self.assertEqual(stats.format_repo(bare), f"{link} (Dec 6, 2026)")

    def test_list_skips_profile_and_archived_repos(self) -> None:
        """Only real, active projects are listed, up to the limit."""
        repos = [make_repo("phajj"), make_repo("Old", isArchived=True)]
        repos += [make_repo(f"App{number}") for number in range(8)]
        lines = stats.render_repo_list(repos, "phajj").splitlines()
        self.assertEqual(len(lines), stats.REPO_LIMIT)
        self.assertIn("App0", lines[0])

    def test_replaces_only_the_marked_section(self) -> None:
        """Text around the markers stays, and running twice changes nothing."""
        readme = f"top\n{stats.START_MARKER}\nold\n{stats.END_MARKER}\nbottom\n"
        updated = stats.replace_section(readme, "new")
        self.assertEqual(updated, readme.replace("old", "new"))
        self.assertEqual(stats.replace_section(updated, "new"), updated)

    def test_rejects_missing_or_swapped_markers(self) -> None:
        """A broken README is never overwritten."""
        for readme in ["none", f"{stats.END_MARKER}{stats.START_MARKER}"]:
            with self.assertRaises(ValueError):
                stats.replace_section(readme, "new")


if __name__ == "__main__":
    unittest.main()
