"""Run the hook as Claude Code does: a separate process in a real folder."""

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HOOK = Path(__file__).resolve().parents[1] / ".claude" / "hooks" / "load_ticket.py"


class LoadTicketTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.folder = temp.name

    def git(self, *args):
        subprocess.run(["git", *args], cwd=self.folder, check=True, capture_output=True)

    def run_hook(self, **env):
        # The ceiling keeps Git from finding a repo above the temporary folder.
        full_env = {
            **os.environ,
            "GIT_CEILING_DIRECTORIES": str(Path(self.folder).resolve().parent),
            **env,
        }
        result = subprocess.run(
            [sys.executable, str(HOOK)],
            cwd=self.folder, env=full_env, input="{}", capture_output=True, text=True,
        )
        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stderr, "")
        return result.stdout

    def run_on_branch(self, branch):
        self.git("init")
        self.git("symbolic-ref", "HEAD", f"refs/heads/{branch}")
        return self.run_hook()

    def assert_ticket(self, branch, ticket):
        output = json.loads(self.run_on_branch(branch))["hookSpecificOutput"]
        self.assertEqual(output["hookEventName"], "SessionStart")
        self.assertIn(f"Jira ticket {ticket}.", output["additionalContext"])

    def test_ticket_at_start(self):
        self.assert_ticket("PROJ-42-fix-login", "PROJ-42")

    def test_ticket_after_slash_with_digit_in_key(self):
        self.assert_ticket("feature/AB2-7", "AB2-7")

    def test_main_is_silent(self):
        self.assertEqual(self.run_on_branch("main"), "")

    def test_lowercase_is_not_a_ticket(self):
        self.assertEqual(self.run_on_branch("release-2026"), "")

    def test_partial_word_is_not_a_ticket(self):
        self.assertEqual(self.run_on_branch("myPROJ-42"), "")

    def test_no_repo_is_silent(self):
        self.assertEqual(self.run_hook(), "")

    def test_detached_head_is_silent(self):
        self.git("init")
        self.git("symbolic-ref", "HEAD", "refs/heads/PROJ-42")
        self.git("-c", "user.name=Test", "-c", "user.email=test@example.com",
                 "-c", "commit.gpgsign=false", "commit", "--allow-empty", "-m", "x")
        self.git("checkout", "--detach")
        self.assertEqual(self.run_hook(), "")

    def test_git_not_installed_is_silent(self):
        self.assertEqual(self.run_hook(PATH=self.folder), "")


if __name__ == "__main__":
    unittest.main()
