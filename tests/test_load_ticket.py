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

    def run_hook(self, stdin="{}", **env):
        # The ceiling keeps Git from finding a repo above the temporary folder.
        full_env = {
            **os.environ,
            "GIT_CEILING_DIRECTORIES": str(Path(self.folder).resolve().parent),
            **env,
        }
        result = subprocess.run(
            [sys.executable, str(HOOK)],
            cwd=self.folder, env=full_env, input=stdin, capture_output=True, text=True,
        )
        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stderr, "")
        return result.stdout

    def run_on_branch(self, branch, stdin="{}"):
        self.git("init")
        self.git("symbolic-ref", "HEAD", f"refs/heads/{branch}")
        return self.run_hook(stdin)

    def assert_ticket(self, branch, ticket):
        output = json.loads(self.run_on_branch(branch))["hookSpecificOutput"]
        self.assertEqual(output["hookEventName"], "SessionStart")
        self.assertIn(f"Jira ticket {ticket}.", output["additionalContext"])

    def test_ticket_at_start(self):
        self.assert_ticket("PROJ-42-fix-login", "PROJ-42")

    def test_ticket_after_slash_with_digit_in_key(self):
        self.assert_ticket("feature/AB2-7", "AB2-7")

    def test_user_sees_which_ticket_was_found(self):
        output = json.loads(self.run_on_branch("PROJ-42-fix-login"))
        self.assertEqual(
            output["systemMessage"], "Jira Handoff: found PROJ-42 in the branch name"
        )

    def test_new_session_sends_first_message(self):
        output = json.loads(self.run_on_branch("PROJ-42", '{"source": "startup"}'))
        self.assertEqual(
            output["hookSpecificOutput"]["initialUserMessage"],
            "Use the pickup skill to load PROJ-42.",
        )

    def test_other_sessions_do_not_send_first_message(self):
        inputs = ['{"source": "resume"}', '{"source": "clear"}', "{}", "[]", "", "bad"]
        for stdin in inputs:
            with self.subTest(stdin=stdin):
                output = json.loads(self.run_on_branch("PROJ-42", stdin))
                self.assertNotIn("initialUserMessage", output["hookSpecificOutput"])
                self.assertIn("PROJ-42", output["hookSpecificOutput"]["additionalContext"])

    def test_main_is_silent(self):
        self.assertEqual(self.run_on_branch("main", '{"source": "startup"}'), "")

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
