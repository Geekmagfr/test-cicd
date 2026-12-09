"""Offline tests of the exact fixed control embedded in the signing workflow."""
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile
import unittest

WORKFLOW = Path(__file__).resolve().parents[1] / ".github/workflows/checkout-evidence.yml"


class CheckoutControlTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        root = Path(self.temp.name)
        self.repo = root / "repo"
        self.repo.mkdir()
        self.output = root / "runner-temp"
        self.output.mkdir()
        self.git("init", "-q")
        self.git("-c", "user.name=Lab", "-c", "user.email=lab@example.invalid",
                 "commit", "-q", "--allow-empty", "-m", "fixture")
        self.sha = self.git("rev-parse", "HEAD")
        text = WORKFLOW.read_text(encoding="utf-8")
        matches = re.findall(r"^          python3 -I - <<'PY'\n((?: {10}.*\n|\n)+?)^          PY$", text, re.M)
        self.assertEqual(len(matches), 1)
        self.code = "\n".join(line[10:] for line in matches[0].splitlines()) + "\n"
        self.env = dict(os.environ, GITHUB_SHA=self.sha,
                        GITHUB_REPOSITORY="Geekmagfr/test-cicd",
                        GITHUB_REPOSITORY_ID="1489013696", GITHUB_EVENT_NAME="push",
                        GITHUB_REF="refs/heads/main", GITHUB_WORKFLOW_SHA=self.sha,
                        GITHUB_WORKFLOW_REF="Geekmagfr/test-cicd/.github/workflows/checkout-evidence.yml@refs/heads/main",
                        GITHUB_JOB="checkout-evidence", RUNNER_ENVIRONMENT="github-hosted",
                        GITHUB_RUN_ID="123", GITHUB_RUN_ATTEMPT="2",
                        RUNNER_TEMP=str(self.output))
        self.report = self.output / "blobora-checkout-evidence" / "report.json"

    def git(self, *args):
        return subprocess.check_output(["git", *args], cwd=self.repo, text=True).strip()

    def control(self, **overrides):
        return subprocess.run(["python3", "-I", "-"], input=self.code,
                              cwd=self.repo, env=dict(self.env, **overrides),
                              text=True, capture_output=True, timeout=15)

    def test_exact_commit(self):
        result = self.control()
        self.assertEqual(result.returncode, 0, result.stderr)
        report = json.loads(self.report.read_text())
        self.assertEqual(report["before_sha"], self.sha)
        self.assertEqual(report["after_sha"], self.sha)
        self.assertEqual(report["expected_sha"], self.sha)
        self.assertEqual(report["run_attempt"], 2)
        self.assertEqual(report["result"], "success")
        self.assertLessEqual(self.report.stat().st_size, 2048)

    def test_wrong_checkout(self):
        result = self.control(GITHUB_SHA="a"*40, GITHUB_WORKFLOW_SHA="a"*40)
        self.assertNotEqual(result.returncode, 0)
        self.assertFalse(self.report.exists())

    def test_dirty_checkout(self):
        (self.repo / "untracked").write_text("fixture")
        self.assertNotEqual(self.control().returncode, 0)
        self.assertFalse(self.report.exists())

    def test_untrusted_event(self):
        self.assertNotEqual(self.control(GITHUB_EVENT_NAME="pull_request").returncode, 0)
        self.assertFalse(self.report.exists())

    def test_wrong_ref(self):
        self.assertNotEqual(self.control(GITHUB_REF="refs/heads/feature").returncode, 0)
        self.assertFalse(self.report.exists())

    def test_wrong_repository_id(self):
        self.assertNotEqual(self.control(GITHUB_REPOSITORY_ID="999").returncode, 0)
        self.assertFalse(self.report.exists())

    def test_wrong_workflow_digest(self):
        self.assertNotEqual(self.control(GITHUB_WORKFLOW_SHA="a"*40).returncode, 0)
        self.assertFalse(self.report.exists())

    def test_self_hosted(self):
        self.assertNotEqual(self.control(RUNNER_ENVIRONMENT="self-hosted").returncode, 0)
        self.assertFalse(self.report.exists())

    def test_wrong_job(self):
        self.assertNotEqual(self.control(GITHUB_JOB="other").returncode, 0)
        self.assertFalse(self.report.exists())

    def test_invalid_attempt(self):
        self.assertNotEqual(self.control(GITHUB_RUN_ATTEMPT="0").returncode, 0)
        self.assertFalse(self.report.exists())

    def test_existing_report_directory(self):
        self.report.parent.mkdir()
        self.assertNotEqual(self.control().returncode, 0)
        self.assertFalse(self.report.exists())


if __name__ == "__main__":
    unittest.main()
