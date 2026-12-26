from datetime import datetime, timezone
from pathlib import Path
from tempfile import TemporaryDirectory
import os
import re
import unittest
from unittest.mock import patch
from urllib.error import HTTPError

from scripts import sync_repos as sync


def project(name, **overrides):
    return {"name": name, "html_url": f"https://github.com/{sync.USERNAME}/{name}", **overrides}


NOW = datetime(2026, 12, 26, tzinfo=timezone.utc)
PAGE = """Intro
<!-- START_FEATURED -->
old feature
<!-- END_FEATURED -->
My experience
<!-- START_PORTFOLIO -->
old table
<!-- END_PORTFOLIO -->
Footer
"""


class PortfolioTests(unittest.TestCase):
    def test_public_table_excludes_private_archived_and_forked_projects(self):
        repos = [project("BlindStrike", private=True), project("Reflectra", fork=True),
                 project("Draft", archived=True), project("Backup", private=True),
                 project(sync.PROFILE_REPO), project("Example"), project("example"),
                 project("Internal", visibility="internal"), project("portfolio"),
                 project("CodeSentinel"), project("recon-arsenal")]
        rows = sync.format_portfolio_table(repos).splitlines()[2:]
        self.assertEqual(len(rows), 1)
        self.assertIn("[Example]", rows[0])
        page = sync.render(PAGE, repos, {}, {})
        self.assertNotIn("BlindStrike", page)
        self.assertIn("**1** listed project", page)

    def test_releases_are_not_guessed_from_project_pages(self):
        repos = [project("ForensicForge"), project("authentix-enterprise"),
                 project("Reflectra"), project("upcoming")]
        page = sync.render(PAGE, repos, {"forensicforge": "v5.1.6", "reflectra": "v8.0.0"}, {})
        self.assertIn("ForensicForge/releases/latest", page)
        self.assertIn("Release v5.1.6", page)
        self.assertIn("[v8.0.0]", page)
        self.assertNotIn("authentix-enterprise/releases", page)
        self.assertNotIn("upcoming/releases", page)
        self.assertNotIn("Live Demo", page)
        self.assertNotIn("ForensicForge", page.split("<!-- START_PORTFOLIO -->")[1])

    def test_order_activity_and_case_insensitive_featured_matching(self):
        repos = [project("zulu"), project("blindstrike", stargazers_count=3),
                 project("ForensicForge", pushed_at="2026-12-25T19:17:35Z", stargazers_count=4),
                 project("Ada", pushed_at="2026-06-01T10:00:00Z"),
                 project("hidden", private=True, stargazers_count=12)]
        commits = {"forensicforge": 3, "hidden": 8}
        page = sync.render(PAGE, repos, {}, commits)
        self.assertEqual(page, sync.render(PAGE, reversed(repos), {}, commits))
        self.assertIn("**4** listed projects", page)
        self.assertIn("**3** commits across **1** project in the last 30 days", page)
        self.assertIn("**7** stars", page)
        self.assertLess(page.index("ForensicForge"), page.index("BlindStrike"))
        self.assertLess(page.index("[Ada]"), page.index("[zulu]"))

    def test_table_escapes_markup_and_newlines(self):
        repos = [project("my-project", description="One | two\nC:\\project <em>[link]</em>")]
        row = sync.format_portfolio_table(repos).splitlines()[-1]
        self.assertEqual(len(re.findall(r"(?<!\\)\|", row)), 3)
        self.assertIn(r"One \| two C:\\project", row)
        self.assertNotIn("<em>", row)
        self.assertIn(r"\[link\]", row)

    def test_sync_is_repeatable_and_preserves_table_boundaries(self):
        repos = [project("BlindStrike"), project("Example"), project("Private", private=True)]
        with TemporaryDirectory() as folder, patch.object(sync, "fetch_repos", return_value=repos), \
                patch.object(sync, "latest_release", return_value="v2.3.4") as release:
            previous = os.getcwd()
            try:
                os.chdir(folder)
                path = Path("README.md")
                path.write_text(PAGE, encoding="utf-8")
                sync.update_readme()
                first = path.read_text(encoding="utf-8")
                sync.update_readme()
                self.assertEqual(path.read_text(encoding="utf-8"), first)
                self.assertEqual(release.call_count, 4)
                release.side_effect = OSError("offline")
                with self.assertRaises(OSError):
                    sync.update_readme()
                self.assertEqual(path.read_text(encoding="utf-8"), first)
            finally:
                os.chdir(previous)
        self.assertTrue(first.startswith("Intro\n<!-- START_FEATURED -->\n"))
        self.assertIn("<!-- END_FEATURED -->\nMy experience\n<!-- START_PORTFOLIO -->", first)
        self.assertTrue(first.endswith("<!-- END_PORTFOLIO -->\nFooter\n"))
        self.assertNotIn("old table", first)

    def test_missing_or_duplicate_blocks_and_empty_results_do_not_append(self):
        with self.assertRaises(RuntimeError):
            sync.render(PAGE, [], {}, {})
        for bad in [PAGE + PAGE, PAGE.replace("END_PORTFOLIO", "OTHER"), ""]:
            with self.assertRaises(ValueError):
                sync.render(bad, [project("A")], {}, {})

    def test_pagination_and_published_release_only(self):
        with patch.object(sync, "github", side_effect=[[project(str(i)) for i in range(100)],
                                                      [project("last")]]):
            self.assertEqual(len(sync.fetch_repos()), 101)
        for flag in ["draft", "prerelease"]:
            with patch.object(sync, "github", return_value={flag: True, "tag_name": "preview"}):
                self.assertIsNone(sync.latest_release("example"))
        with patch.object(sync, "github", return_value={"tag_name": "v2.3.0"}):
            self.assertEqual(sync.latest_release("example"), "v2.3.0")
        with patch.object(sync, "github", side_effect=HTTPError("", 404, "not found", {}, None)):
            self.assertIsNone(sync.latest_release("example"))
        with patch.object(sync, "github", side_effect=HTTPError("", 503, "unavailable", {}, None)):
            with self.assertRaises(HTTPError):
                sync.latest_release("example")

    def test_activity_only_counts_recent_default_branch_commits_by_the_owner(self):
        with patch.object(sync, "github", side_effect=[[{}] * 100, [{}] * 8]) as api:
            self.assertEqual(sync.recent_commits(project("old", pushed_at="2026-11-20T01:02:03Z"), NOW), 0)
            self.assertEqual(sync.recent_commits(project("empty"), NOW), 0)
            api.assert_not_called()
            repo = project("current", pushed_at="2026-12-26T12:00:00Z")
            self.assertEqual(sync.recent_commits(repo, NOW), 108)
            self.assertIn("author=" + sync.USERNAME, api.call_args.args[0])
            self.assertIn("since=2026-12-26T00:00:00Z", api.call_args.args[0])
            self.assertIn("page=2", api.call_args.args[0])

    def test_failed_fetch_does_not_report_a_successful_sync(self):
        with patch.object(sync.urllib.request, "urlopen", side_effect=OSError("offline")):
            with self.assertRaises(OSError):
                sync.update_readme()
