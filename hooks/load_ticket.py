"""SessionStart hook: if the Git branch names a Jira ticket, ask Claude to load it.

Hooks can't use MCP servers when a session launches, so this script never talks to
Jira. It only adds an instruction, and Claude reads the ticket itself.

It must never break a session: with no ticket, no repo or any error, it prints
nothing and exits 0.
"""

import json
import re
import subprocess
import sys

# Uppercase only, so "release-2026" isn't mistaken for a ticket. The lookarounds
# stop a match from starting or ending in the middle of a longer word.
TICKET = re.compile(r"(?<![A-Za-z0-9])[A-Z][A-Z0-9]+-[1-9][0-9]*(?![A-Za-z0-9])")


def find_ticket(branch):
    """Return the first ticket ID in a branch name, or None."""
    match = TICKET.search(branch)
    return match.group() if match else None


def current_branch():
    """Return the branch name, or "" outside a repo or on a detached HEAD."""
    result = subprocess.run(
        ["git", "branch", "--show-current"],
        capture_output=True,
        text=True,
        timeout=5,  # below the hook's own 10-second limit
    )
    return result.stdout.strip() if result.returncode == 0 else ""


def is_new_session():
    """Return True only for a brand-new session, not a resumed or cleared one."""
    try:
        return json.load(sys.stdin).get("source") == "startup"
    except (ValueError, AttributeError):
        return False  # Unreadable input: the ticket still loads on the first message.


def build_output(ticket, new_session):
    """Return the JSON structure Claude Code expects from a SessionStart hook."""
    context = (
        f"The current Git branch refers to Jira ticket {ticket}. When the user sends "
        f"their first message, use the pickup skill to load {ticket}, give a brief "
        "summary, then answer the message. If Jira can't be reached, say so in one "
        "line and carry on with the user's request. Do not guess ticket contents."
    )
    output = {
        # Shown to the user. Only claims what the hook knows: Jira isn't read yet.
        "systemMessage": f"Jira Handoff: found {ticket} in the branch name",
        # Given to Claude.
        "hookSpecificOutput": {
            "hookEventName": "SessionStart",
            "additionalContext": context,
        },
    }
    if new_session:
        # Sent as the first message, so the ticket loads without the user typing.
        # VS Code uses this; interactive terminal sessions rely on the context above.
        output["hookSpecificOutput"]["initialUserMessage"] = (
            f"Use the pickup skill to load {ticket}."
        )
    return output


def main():
    try:
        ticket = find_ticket(current_branch())
        if ticket:
            print(json.dumps(build_output(ticket, is_new_session())))
    except Exception:
        pass  # A missing ticket summary is better than a broken session.


if __name__ == "__main__":
    main()
