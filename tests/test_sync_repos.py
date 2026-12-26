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

    def test_sync_is_repeatable_updates_badge_and_writes_valid_svg(self):
        before = (
            '<img src="https://img.shields.io/badge/GitHub-20%2B%20Repositories-181717'
            '?style=for-the-badge&logo=github&logoColor=white" alt="GitHub">\n'
            "Intro\n<!-- START_PORTFOLIO -->\nold\n<!-- END_PORTFOLIO -->\nFooter\n"
        )
        repos = [
            project(sync.PROFILE_REPO, language="HTML", stargazers_count=1, forks_count=0),
            project("my-project", description="One | two\nC:\\project", language="Python", stargazers_count=5, forks_count=2),
        ]
        with tempfile.TemporaryDirectory() as folder, \
             patch.object(sync, "fetch_repos", return_value=repos), \
             patch.object(sync, "fetch_latest_release_tag", return_value="v1.2.3"):
            previous = os.getcwd()
            try:
                os.chdir(folder)
                path = Path("README.md")
                path.write_text(before, encoding="utf-8")
                sync.update_readme()
                first = path.read_text(encoding="utf-8")
                svg = (Path("assets") / "telemetry.svg").read_text(encoding="utf-8")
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

        ET.fromstring(svg)
        self.assertIn("6", svg)  # total stars (1 + 5)
        self.assertIn("2 forks", svg)
        self.assertNotIn("0.00%", svg)

    def test_telemetry_svg_escapes_special_language_names(self):
        repos = [project("EdgeTool", language="C<&>", stargazers_count=3, forks_count=1)]
        svg = sync.render_telemetry_svg(repos, release_tags={"EdgeTool": "v1.0.0"}, updated_utc="2026-12-26 10:00 UTC")
        root = ET.fromstring(svg)
        self.assertTrue(root.tag.endswith("svg"))
        self.assertIn("C&lt;&amp;&gt;", svg)
        self.assertNotIn("0.00%", svg)

    def test_release_fetch_404_returns_none(self):
        err = sync.urllib.error.HTTPError("https://example", 404, "Not Found", {}, None)
        with patch.object(sync, "_github_get_json", side_effect=err):
            self.assertIsNone(sync.fetch_latest_release_tag("MissingRelease"))

    def test_failed_fetch_does_not_report_a_successful_sync(self):
        with patch.object(sync.urllib.request, "urlopen", side_effect=OSError("offline")):
            with self.assertRaises(OSError):
                sync.update_readme()
