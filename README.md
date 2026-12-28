# Jira Context Handoff

When a ticket changes hands, the Claude Code context goes with it. `/handoff` posts
a short note to the Jira ticket: what was done, what failed and what's next.
`/pickup` reads it back in the next person's session.

**Status:** early. The hook has automated tests. Loading and posting notes have been
tried on one test Jira site.

## Install

You need Claude Code, Git, Python 3 (as `python3`) and an Atlassian Cloud site with
Jira. Use a test site with made-up data.

1. In Claude Code, run:

   ```
   /plugin marketplace add tranpaul707/Claude_Jira_Context
   /plugin install jira-handoff@jira-context
   ```

2. Start a new session, run `/mcp`, choose the `atlassian` server and sign in through
   the browser.
3. Ask "List my Jira projects" to check the connection.

The hook runs in every project where the plugin is enabled. It does nothing unless the
branch name contains a ticket ID.

Anything after the ticket ID can be named whatever you desire

## Example Use Case

1. Create a branch named after a ticket: `git switch -c PROJ-42-fix-login`
2. Do some work, then run `/jira-handoff:handoff`. Edit, approve or reject the draft.
3. Start a new session on the same branch. In VS Code, Claude should load the ticket automatically
   and say what's left without being asked. Use your Claude IDE Agent window or the chat terminal.
   You can also run `/jira-handoff:pickup PROJ-42` yourself, from any branch.

## How it works

| File | Purpose |
| --- | --- |
| `.claude-plugin/plugin.json` | Names and describes the plugin |
| `.claude-plugin/marketplace.json` | Lets Claude Code install it from this repo |
| `.mcp.json` | Connects Claude Code to Atlassian's official MCP server |
| `skills/pickup/SKILL.md` | Reads a ticket and its newest note |
| `skills/handoff/SKILL.md` | Drafts a note and posts it after approval |
| `hooks/load_ticket.py` | Finds the ticket ID in the branch name at session start |
| `hooks/hooks.json` | Registers the hook |

There is no Jira API client here: the Atlassian server does all reading and writing.
The hook only adds an instruction, because hooks can't use MCP servers when a session
launches. Claude then reads the ticket itself.

## Safety

`/handoff` tells Claude to show the exact text and wait for a yes, and to only add
comments. These are instructions to Claude, not a technical lock, so also keep Claude
Code's permission prompt on for Atlassian write tools.

## Limits

- Ticket IDs in branch names must be uppercase. Something like `UTF-8-cleanup` would
  be mistaken for a ticket.
- The hook checks the branch when a session starts, resumes or is cleared, not when
  you switch branches mid-session.

## Develop

Run the tests:

```
python3 -m unittest discover tests
```

Try local changes without installing, from any project:

```
claude --plugin-dir /path/to/Claude_Jira_Context
```

## License

MIT. See [LICENSE](LICENSE).
