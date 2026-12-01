---
name: backlog
description: Keeps the project's backlog, a backlog/ folder with one file per item of work to come back to later. Use when something comes up that should wait (a gap in the code, a bug outside the task, a feature set aside to keep the scope down), when starting a new plan or project (to check for related items), when finishing a backlog item (its file is deleted with the fix), when the work depends on a change in another project (to add a request to that project's backlog), or when finding an issue in another project's code.
---

# Backlog

## What the backlog is

The backlog holds work to come back to later, one Markdown file per item, in a `backlog/` folder. No folder, or an empty one, means the backlog is empty. There's no index file: the folder listing is the list.

## Where it lives

Each repo has at most one backlog, with no subfolders. It goes beside the project's process notes (a `process-notes/` folder, or an older single `process-notes.md` file). Look for them in this order:

1. In the repo that holds the files the item is about. With nested repos, that's the innermost repo holding those files, which isn't always the repo the session started in.
2. Where the project's CLAUDE.md says the process notes are. A project split into a private repo and a shared one keeps its process notes, and so its backlog, in the private repo, and its CLAUDE.md says where.

If neither finds process notes, the backlog goes at the root of the repo. Don't go looking in other repos.

### Committed or not

The backlog is committed only if the process notes are. Run the git commands below in the repo that will hold `backlog/`, with `git -C <repo>`, since that may not be the folder the session is in. For each, exit code 0 means ignored.

- **`backlog/` already exists:** it's settled. It's committed unless `git -C <repo> check-ignore -q backlog/` says it's ignored. Don't ask, and don't add another ignore line.
- **Creating `backlog/`:** go down this list and stop at the first that applies.
  1. `git -C <repo> check-ignore -q backlog/` says it's already ignored. Nothing to add.
  2. `git -C <repo> check-ignore -q process-notes/` (keep the trailing slash), or `process-notes.md` when the project uses the single file, says the process notes are ignored. This works even when the process notes don't exist yet. Add `/backlog/` to `.gitignore`, next to the process-notes line. Keep the leading slash: `backlog/` alone would also ignore any folder named `backlog` deeper in the repo.
  3. The project has process notes that aren't ignored. The backlog is committed. Nothing to add.
  4. No process notes and no ignore rule, in the person's own project: ask once whether the backlog should be committed. If not, add `/backlog/` to `.gitignore`. Either way, from then on the folder exists and answers the question.
  5. The same, in another project (when writing a request there): add `/backlog/` to its `.gitignore` without asking. That repo might be public, so not committing is the safe default. The project's own session can remove the line if it wants the backlog committed.

### Outside the working folder

The backlog can be outside the folder the session started in: in a split project's private repo, or in another project. Each command there can stop to ask the person for permission, so use as few as you can:

- Gather what you need in one shell command: the target repo's CLAUDE.md, a listing of its top folder and its `backlog/`, any item there you want to read, and the `git -C <repo> check-ignore` checks above.
- Write the item. If `.gitignore` needs the `/backlog/` line, read it with Read and add the line with Edit.
- Don't check the files again afterwards.

## Item files

**Name:** `YYYY-MM-DD-slug.md`, with today's date, which shows how long the item has waited. The slug is lowercase words joined by hyphens, about 60 characters at most, and says what the item is, so the name reads on its own in a list: `2026-03-02-retry-failed-invoice-emails.md`, not `2026-03-02-fix-bug.md`. If the name is taken, add `-2`.

**Content:**

```markdown
---
stack: billing-api
requested-by: storefront
---

# Retry failed invoice emails

**Why:** why this needs doing

**What we know:** what's already been found, and how each part was checked

**What needs to change:** when it's known

**Open questions:** if any
```

- **Frontmatter only for the fields that apply,** and no block at all when neither does.
  - `stack:` names the stack, or the part of the repo the item belongs to (an app, a package), so `grep -rl '^stack: billing-api' backlog/` finds all of its items.
  - `requested-by:` names the project that asked, on a request from another project.
- **When nothing has been investigated yet,** `**Investigate:** <what to look into>` can replace What we know and What needs to change. An item can be just that.
- **When you have investigated,** What we know reports what you found and how you checked each part. Mark anything you inferred but didn't check as an inference.
- **Keep the item as short as it can be** while still making sense to someone who wasn't in this conversation.
- **No status, priority or "done" fields.** An item in the folder is open. A finished item is deleted.

## In this project

- **Something comes up that should wait** (a gap in the code, a bug outside the task, a feature set aside to keep the scope down): ask in one line whether to add it to the backlog. If yes, draft the item, show it, and write the file only after the person signs off.
- **The person asks for an item, or says to come back to something later:** write it without a draft, then show what you wrote, so they can ask for changes.
- **Starting a new plan or project:** list the file names in `backlog/`, read the items whose names look related, and ask whether to include them in the plan. If none look related, you can say in a few words that you checked and none relate, but don't list the items.
- **Finishing an item:** delete its file as part of the same work.
  - When the backlog is committed and is in the same repo as the fix, the deletion goes in the same commit as the fix.
  - In a split project the fix and the item can be in different repos, and an ignored backlog has nothing to commit. Delete the file either way.
  - Commit when the person asks, following the project's own commit rules. This skill doesn't commit on its own.
- **Finishing part of an item:** rewrite it to say what's left. Never mark an item done and leave it.
- **An item that's no longer wanted:** delete it when the person says to.
- **Backlog or process notes:** a process note's Next Steps say how the next session continues the current work. The backlog holds work set aside from it, to come back to later.

## In another project

Its backlog goes where "Where it lives" says, in that project. Go straight to the project named; don't list the folders around it or look through other projects. If you don't know where it is, find it with one `find` for its folder name rather than trying paths. That project's CLAUDE.md isn't in your context, so before choosing the folder, read the CLAUDE.md in the target repo, if there is one, and the one in the folder above it, unless that folder is also above your own repo: then its CLAUDE.md is already in your context. A request meant for a split project's shared repo goes to the backlog in its private repo. Keep the commands few, as "Outside the working folder" says.

- **Your work depends on a change there:** write a request into its backlog without asking first. Then tell the person in one line which project and which file you wrote, and name any `.gitignore` change. Don't commit the file, and don't mention that it's uncommitted. That project's own sessions commit it.
- **You find an issue in its code:** tell the person what you found and ask whether to add it to that project's backlog. If yes, write it the same way.

**Report the problem, and leave the research to that project's agent.** Say what's changing or what you found, and how that project might be affected. Don't trace every place it's affected or design the fix: the project's own agent knows its code and does that. Set `requested-by:` to the name of the project asking.

A good request:

```markdown
---
requested-by: email-service
---

# send-email now rejects attachments over 10 MB

**Why:** email-service's `send-email` now fails with a `ValidationError` when an attachment is
over 10 MB, instead of sending it and letting the mail provider bounce it. This project calls
`send-email` with attachments, so some of those calls may now fail where they didn't before.

**Investigate:** whether any of this project's emails can carry an attachment that large, and what
should happen when one does.
```

Not this: a list of every place the project calls `send-email`, which of those catch errors, and a fix for each. That's the project's own agent's work.
