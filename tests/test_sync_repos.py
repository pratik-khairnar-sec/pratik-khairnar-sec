from pathlib import Path
import os
import re
import tempfile
import unittest
from unittest.mock import patch
import xml.etree.ElementTree as ET

from scripts import sync_repos as sync


def project(name, **overrides):
    return {"name": name, "html_url": f"https://github.com/{sync.USERNAME}/{name}", **overrides}


class PortfolioTests(unittest.TestCase):
    def test_public_table_excludes_private_archived_and_forked_projects(self):
        repos = [
            project("portfolio", private=True),
            project("Reflectra", fork=True),
            project("Draft", archived=True),
            project("Backup", private=True),
            project(sync.PROFILE_REPO),
            project("Example"),
            project("example"),
        ]
        rows = sync.format_portfolio_table(repos).splitlines()[2:]
        self.assertEqual(len(rows), 1)
        self.assertIn("[`Example`]", rows[0])

    def test_release_link_preserves_project_name_and_live_tag(self):
        repo = project("SampleTool")
        repo["homepage"] = repo["html_url"] + "/releases/latest"
        row = sync.format_portfolio_table([repo], release_tags={"SampleTool": "v2.4.0"}).splitlines()[-1]
        self.assertIn("**SampleTool**", row)
        self.assertIn("`v2.4.0`", row)
        self.assertIn("Latest release", row)
        self.assertNotIn("Live Demo", row)

        ff = project("ForensicForge")
        ff_row = sync.format_portfolio_table([ff], release_tags={"ForensicForge": "v5.2.0"}).splitlines()[-1]
        self.assertIn("**ForensicForge**", ff_row)
        self.assertIn("`v5.2.0`", ff_row)
        self.assertIn("https://github.com/pratik-khairnar-sec/ForensicForge/releases/latest", ff_row)
        self.assertNotIn("github.io/ForensicForge/", ff_row)

    def test_sync_is_repeatable_updates_badge_and_writes_all_svgs(self):
        before = (
            '<img src="https://img.shields.io/badge/GitHub-20%2B%20Repositories-181717'
            '?style=for-the-badge&logo=github&logoColor=white" alt="GitHub">\n'
            "Intro\n<!-- START_PORTFOLIO -->\nold\n<!-- END_PORTFOLIO -->\nFooter\n"
        )
        repos = [
            project(sync.PROFILE_REPO, language="HTML", stargazers_count=1, forks_count=0),
            project("my-project", description="One | two\nC:\\project", language="Python", stargazers_count=5, forks_count=2),
        ]
        sample_contrib = {
            "total": 120,
            "days": [
                {"contributionCount": i % 5, "date": f"2026-12-{i + 1:02d}"}
                for i in range(10)
            ] + [{"contributionCount": 7, "date": "2026-12-11"}],
        }
        with tempfile.TemporaryDirectory() as folder, \
             patch.object(sync, "fetch_repos", return_value=repos), \
             patch.object(sync, "fetch_latest_release_tag", return_value="v1.2.3"), \
             patch.object(sync, "fetch_contributions", return_value=sample_contrib):
            previous = os.getcwd()
            try:
                os.chdir(folder)
                path = Path("README.md")
                path.write_text(before, encoding="utf-8")
                sync.update_readme()
                first = path.read_text(encoding="utf-8")
                tel_svg = (Path("assets") / "telemetry.svg").read_text(encoding="utf-8")
                cards_svg = (Path("assets") / "arsenal-cards.svg").read_text(encoding="utf-8")
                act_svg = (Path("assets") / "activity.svg").read_text(encoding="utf-8")
                sync.update_readme()
                self.assertEqual(path.read_text(encoding="utf-8"), first)
            finally:
                os.chdir(previous)

        self.assertIn("GitHub-2%20Public%20Repos-181717", first)
        self.assertNotIn("20%2B%20Repositories", first)
        self.assertIn("Intro\n<!-- START_PORTFOLIO -->\n", first)
        self.assertTrue(first.endswith("<!-- END_PORTFOLIO -->\nFooter\n"))
        row = first.splitlines()[5]
        self.assertEqual(len(re.findall(r"(?<!\\)\|", row)), 7)
        self.assertIn(r"One \| two C:\\project", row)
        self.assertIn("`v1.2.3`", row)

        ET.fromstring(tel_svg)
        ET.fromstring(cards_svg)
        ET.fromstring(act_svg)
        self.assertIn("6", tel_svg)
        self.assertIn("2 forks", tel_svg)
        self.assertNotIn("0.00%", tel_svg)
        self.assertIn("120", act_svg)
        self.assertIn("7 (12-11)", act_svg)

    def test_contrib_metrics_streak_and_peak(self):
        days = [
            {"contributionCount": 0, "date": "2026-12-23"},
            {"contributionCount": 12, "date": "2026-12-24"},
            {"contributionCount": 3, "date": "2026-12-25"},
            {"contributionCount": 5, "date": "2026-12-26"},
        ]
        m = sync.compute_contrib_metrics(days)
        self.assertEqual(m["last_30"], 20)
        self.assertEqual(m["active_days"], 3)
        self.assertEqual(m["streak"], 3)
        self.assertEqual(m["peak_count"], 12)
        self.assertEqual(m["peak_date"], "2026-12-24")

    def test_telemetry_and_cards_escape_special_names(self):
        repos = [project("EdgeTool", language="C<&>", description="A & B <tag>", stargazers_count=3, forks_count=1)]
        tel = sync.render_telemetry_svg(repos, release_tags={"EdgeTool": "v1.0.0"}, updated_utc="2026-12-26 10:00 UTC")
        cards = sync.render_arsenal_cards_svg(repos, release_tags={"EdgeTool": "v1.0.0"})
        ET.fromstring(tel)
        ET.fromstring(cards)
        self.assertIn("C&lt;&amp;&gt;", tel)
        self.assertIn("A &amp; B &lt;tag&gt;", cards)

    def test_release_fetch_404_returns_none(self):
        err = sync.urllib.error.HTTPError("https://example", 404, "Not Found", {}, None)
        with patch.object(sync, "_github_get_json", side_effect=err):
            self.assertIsNone(sync.fetch_latest_release_tag("MissingRelease"))

    def test_missing_token_skips_activity_gracefully(self):
        with patch.dict(os.environ, {}, clear=True):
            self.assertIsNone(sync.fetch_contributions())

    def test_failed_fetch_does_not_report_a_successful_sync(self):
        with patch.object(sync.urllib.request, "urlopen", side_effect=OSError("offline")):
            with self.assertRaises(OSError):
                sync.update_readme()
