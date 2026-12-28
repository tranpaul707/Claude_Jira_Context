# Jira Context Handoff

When a ticket changes hands, the Claude Code context goes with it. `/handoff` posts
a short note to the Jira ticket: what was done, what failed and what's next.
`/pickup` reads it back in the next person's session.

**Status:** early. The hook has automated tests. The Jira steps have not yet been
tested against a real Jira site.

## How it works

| File | Purpose |
| --- | --- |
| `.mcp.json` | Connects Claude Code to Atlassian's official MCP server |
| `.claude/skills/pickup/SKILL.md` | `/pickup`: read a ticket and its newest note |
| `.claude/skills/handoff/SKILL.md` | `/handoff`: draft a note, post it after approval |
| `.claude/hooks/load_ticket.py` | Finds the ticket ID in the branch name at session start |
| `.claude/settings.json` | Registers the hook |

There is no Jira API client here: the Atlassian server does all reading and writing.
The hook only adds an instruction, because hooks can't use MCP servers when a session
launches. Claude then reads the ticket itself.

## Setup

You need Claude Code, Git, Python 3 and an Atlassian Cloud site with Jira. Use a test
site with made-up data.

1. Open this folder in Claude Code and approve the `atlassian` server if asked.
2. Run `/mcp`, choose `atlassian` and sign in through the browser.
3. Ask "List my Jira projects" to check the connection.

## Demo

1. Create a branch named after a test ticket: `git switch -c PROJ-42-fix-login`
2. Do some work, then run `/handoff`. Edit, approve or reject the draft.
3. Start a new session on the same branch. In VS Code, Claude should load the ticket
   and say what's left without being asked. In the terminal, send a message first.
   You can also run `/pickup PROJ-42` yourself.

## Safety

`/handoff` tells Claude to show the exact text and wait for a yes, and to only add
comments. These are instructions to Claude, not a technical lock, so also keep Claude
Code's permission prompt on for Atlassian write tools.

## Limits

- Ticket IDs in branch names must be uppercase. Something like `UTF-8-cleanup` would
  be mistaken for a ticket.
- The hook checks the branch when a session starts, resumes or is cleared, not when
  you switch branches mid-session.

## Tests

```
python3 -m unittest discover tests
```
