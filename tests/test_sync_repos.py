from pathlib import Path
import os
import re
import tempfile
import unittest
from unittest.mock import patch

from scripts import sync_repos as sync


def project(name, **overrides):
    return {"name": name, "html_url": f"https://github.com/{sync.USERNAME}/{name}", **overrides}


class PortfolioTests(unittest.TestCase):
    def test_public_table_excludes_private_archived_and_forked_projects(self):
        repos = [project("portfolio", private=True), project("Reflectra", fork=True),
                 project("Draft", archived=True), project("Backup", private=True),
                 project(sync.PROFILE_REPO), project("Example"), project("example")]
        rows = sync.format_portfolio_table(repos).splitlines()[2:]
        self.assertEqual(len(rows), 1)
        self.assertIn("[`Example`]", rows[0])

    def test_release_link_preserves_project_name(self):
        repo = project("SampleTool")
        repo["homepage"] = repo["html_url"] + "/releases/latest"
        row = sync.format_portfolio_table([repo]).splitlines()[-1]
        self.assertIn("**SampleTool**", row)
        self.assertIn("Latest release", row)
        self.assertNotIn("Live Demo", row)

        ff_row = sync.format_portfolio_table([project("ForensicForge")]).splitlines()[-1]
        self.assertIn("**ForensicForge**", ff_row)
        self.assertIn("v5.1.6", ff_row)
        self.assertIn("https://pratik-khairnar-sec.github.io/ForensicForge/", ff_row)

    def test_sync_is_repeatable_and_preserves_table_boundaries(self):
        before = "Intro\n<!-- START_PORTFOLIO -->\nold\n<!-- END_PORTFOLIO -->\nFooter\n"
        repos = [project("my-project", description="One | two\nC:\\project")]
        with tempfile.TemporaryDirectory() as folder, patch.object(sync, "fetch_repos", return_value=repos):
            previous = os.getcwd()
            try:
                os.chdir(folder)
                path = Path("README.md")
                path.write_text(before, encoding="utf-8")
                sync.update_readme()
                first = path.read_text(encoding="utf-8")
                sync.update_readme()
                self.assertEqual(path.read_text(encoding="utf-8"), first)
            finally:
                os.chdir(previous)
        self.assertTrue(first.startswith("Intro\n<!-- START_PORTFOLIO -->\n"))
        self.assertTrue(first.endswith("<!-- END_PORTFOLIO -->\nFooter\n"))
        row = first.splitlines()[4]
        self.assertEqual(len(re.findall(r"(?<!\\)\|", row)), 7)
        self.assertIn(r"One \| two C:\\project", row)

    def test_failed_fetch_does_not_report_a_successful_sync(self):
        with patch.object(sync.urllib.request, "urlopen", side_effect=OSError("offline")):
            with self.assertRaises(OSError):
                sync.update_readme()
