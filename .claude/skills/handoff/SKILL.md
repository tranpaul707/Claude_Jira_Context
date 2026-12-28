---
name: handoff
description: Draft a short handoff note from this session and Git, then post it to the Jira ticket after the user approves the exact text.
argument-hint: "[TICKET-ID]"
disable-model-invocation: true
---

# Hand off a ticket

Argument: $ARGUMENTS

## 1. Find the ticket ID

Use the argument if there is one. Otherwise look for an uppercase ID such as
`PROJ-42` in the output of `git branch --show-current`. If neither has one, ask
for the ID and stop.

## 2. Gather evidence

Run `git status --short`, `git log --oneline -10`, `git diff --stat HEAD` and
`git rev-parse --short HEAD`. Then look back through this session for what was
tried, what failed, and which tests ran with what result.

Do not run tests or change code to improve the note. It reports what happened.

## 3. Draft the note

Under 150 words, in this format. The first line must be exactly `Handoff note`,
because /pickup searches for it.

```
Handoff note
Commit: <hash, plus "uncommitted changes" if any>
Done: <what was finished>
Failed: <what was tried and why it didn't work, or "none">
Tests: <what was run and the result, or "not run">
Next: <what is left>
```

- Back each claim with a commit, a command that ran, or something said in this
  session. Mark anything else "(unverified)".
- Never say tests pass unless they ran in this session and passed. If code changed
  after the last run, say so.
- Leave out secrets, customer data and private code.

## 4. Get approval

Show the ticket ID and the exact text, ask whether to post it, and end your turn.

- Running /handoff is not approval. Only a clear yes to this exact text is.
- If the user edits it or asks for changes, show the new full text and ask again.
- If they reject it, post nothing and say nothing was posted.

## 5. Post it

Use the `atlassian` MCP server to add **one new comment** with the approved text,
unchanged. The tool, `addOrEditJiraIssueComment`, can also edit: never pass it an
existing comment's ID. Never edit or delete comments, and never change the
ticket's status, assignee, description or other fields.

Send the note as HTML (`contentFormat: html`) with each line in its own `<p>`, so
Jira keeps the line breaks. Escape `&`, `<` and `>` in the text. If HTML is
rejected, post nothing; tell the user and show the text to paste by hand.

Then read the comment back. Confirm that it is there and its first line is still
exactly `Handoff note`. If the formatting changed, tell the user; do not repost
without approval.

If posting fails, say so and show the text so it can be pasted by hand. After a
timeout, check the comments before suggesting a retry, to avoid a duplicate.
