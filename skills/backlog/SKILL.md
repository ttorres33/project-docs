---
name: backlog
description: Keeps the project's backlog, a backlog/ folder with one file per item of work, each with a status that says whose turn it is. Use when something comes up that should wait (a gap in the code, a bug outside the task, a feature set aside to keep the scope down), when starting a new plan or project (to check for related items), when the person moves an item between statuses (approving, sending back, pausing, releasing a claim), when starting work on an item in a regular session, when finishing or deleting an item, when the work depends on a change in another project (to add a request to that project's backlog), or when finding an issue in another project's code.
---

# Backlog

## What the backlog is

The backlog holds work to come back to later, one Markdown file per item, in a `backlog/` folder. No folder, or an empty one, means the backlog is empty. There's no index file: the folder listing is the list.

Each item has a status that says whose turn it is: Claude's, to investigate, plan or build it, or the person's, to review what Claude did. The work skill (`/project-docs:work`) takes items whose turn is Claude's, one step at a time. This skill covers the items themselves: writing them, moving them between statuses, and working on one in a regular session.

## Where it lives

Each repo has at most one backlog, with no subfolders. It goes beside the project's process notes (a `process-notes/` folder, or an older single `process-notes.md` file). Look for them in this order:

1. In the repo that holds the files the item is about. With nested repos, that's the innermost repo holding those files, which isn't always the repo the session started in.
2. Where the project's CLAUDE.md says the process notes are. A project split into a private repo and a shared one keeps its process notes, and so its backlog, in the private repo, and its CLAUDE.md says where.

If neither finds process notes, the backlog goes at the root of the repo. Don't go looking in other repos.

**Inside a worktree.** A session working in a git worktree under `.claude/worktrees/` uses the main folder's backlog, never the worktree's copy of `backlog/`. Print the main folder's path with `git worktree list --porcelain | sed -n '1s/^worktree //p'`, and quote it wherever you use it, since it can contain spaces.

### Committed or not

The backlog is committed only if the process notes are. Run the git commands below in the repo that will hold `backlog/`, with `git -C <repo>`, since that may not be the folder the session is in. For each, exit code 0 means ignored.

- **`backlog/` already exists:** it's settled. It's committed unless `git -C <repo> check-ignore -q backlog/` says it's ignored. Don't ask, and don't add another ignore line.
- **Creating `backlog/`:** go down this list and stop at the first that applies.
  1. `git -C <repo> check-ignore -q backlog/` says it's already ignored. Nothing to add.
  2. `git -C <repo> check-ignore -q process-notes/` (keep the trailing slash), or `process-notes.md` when the project uses the single file, says the process notes are ignored. This works even when the process notes don't exist yet. Add `/backlog/` to `.gitignore`, next to the process-notes line. Keep the leading slash: `backlog/` alone would also ignore any folder named `backlog` deeper in the repo.
  3. The project has process notes that aren't ignored. The backlog is committed. Nothing to add.
  4. No process notes and no ignore rule, in the person's own project: ask once whether the backlog should be committed. If not, add `/backlog/` to `.gitignore`. Either way, from then on the folder exists and answers the question.
  5. The same, in another project (when writing a request there): add `/backlog/` to its `.gitignore` without asking. That repo might be public, so not committing is the safe default. The project's own session can remove the line if it wants the backlog committed.

Where the backlog is ignored, committing an item commits nothing, and that's expected. The same goes for plans kept in an ignored folder.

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
status: ready-to-investigate
requested-by: storefront
stack: billing-api
---

# Retry failed invoice emails

**Why:** why this needs doing

**What we know:** what's already been found, and how each part was checked

**What needs to change:** when it's known

**Open questions:** if any
```

**Title:** every item has a `# ` title line after the frontmatter. `/work` finds items by it.

**Frontmatter:**
- **`status:`** on every item; see Statuses. A new item starts at `ready-to-investigate`, with two exceptions: one written to start work in a regular session (see Working on an item), and one whose work has to wait for a known date, which starts at `paused` with a `revisit:` date (see Revisit dates). An item with no `status:` line counts as `ready-to-investigate`.
- **`requested-by:`** on every item, naming who asked:
  - **A project:** a request from another project, or an item a project's agent suggested and the person approved. Use the top-level folder under the projects folder, `${user_config.projects_folder}`, that holds the asking repo: for `<projects folder>/clients/acme-private`, that's `clients`. If the setting is empty, or appears here as its literal `${user_config...}` text because it was never saved, use the asking repo's own folder name.
  - **The person:** an item they asked for ("add this to the backlog", "come back to this later"). Use their first name: the first word of `git config user.name` in the repo, in lowercase.
- **`stack:`** only when it applies: the stack, or the part of the repo the item belongs to (an app, a package), so `grep -rl '^stack: billing-api' backlog/` finds all of its items.
- **`revisit:`** only on a `paused` item, and optional: the date, `YYYY-MM-DD`, from which `/work` picks the item up again (see Revisit dates). It counts only while the status is `paused`.
- **`claimed-by:` and `session-id:`** while a session works on the item (see Claiming).

**Sections,** each added by the step that needs it, never replacing an earlier one:
- `**Why:**`, `**What we know:**`, `**What needs to change:**`, and `**Open questions:**` or `**Investigate:**`, written with the item.
  - When nothing has been investigated yet, `**Investigate:** <what to look into>` can replace What we know and What needs to change. An item can be just that.
  - When you have investigated, What we know reports what you found and how you checked each part. Mark anything you inferred but didn't check as an inference.
- `**Plan:**` the plan's path, once there is one.
- `**Branch:**` the branch and each worktree folder, while a build is open.
- `**Results:**` what a build checked and found.
- `**Feedback:**` dated notes from the person, written by Claude from what they said in a session, or by them by hand.
- `**Blocked:**` what stopped a step and what was tried (see Statuses). It comes off when a later step gets past it, and a new blocker replaces it.

**Keep the item as short as it can be** while still making sense to someone who wasn't in this conversation. There are no priority or "done" fields: an item in the folder is open, and a finished item is deleted.

**The item only ever changes on main,** in the main folder of the repo that holds the backlog. A session working in a worktree never edits the worktree's copy. During a build, every edit to the item happens before the session enters a worktree or after it leaves one.

## Statuses

| Status | Whose turn | What happens next |
|---|---|---|
| `ready-to-investigate` | Claude | `/work` answers the open questions |
| `investigating` | Claude, claimed | |
| `waiting-for-review` | the person | they read the answers, then set `ready-to-plan`, send it back to `ready-to-investigate` with more questions, pause it, or delete the item |
| `ready-to-plan` | Claude | `/work` writes the plan |
| `planning` | Claude, claimed | |
| `waiting-for-plan-approval` | the person | `ready-to-build`, or back to `ready-to-plan` with feedback |
| `ready-to-build` | Claude | `/work` builds on a branch |
| `building` | Claude, claimed | |
| `waiting-for-sign-off` | the person | their yes, said in a session: Claude merges into main, deletes the item, and removes the branch and its folder; then they deploy if the project deploys. Or back to `ready-to-build` with feedback |
| `paused` | the person | nothing picks it up; they set whatever status they want after reviewing it. With a `revisit:` date, it's Claude's turn from that date on: `/work` checks whether the reason it was paused still holds |

- **Who moves an item:** Claude moves it from a `ready-to` status to its in-progress status, and on to the next `waiting-for` status. Only the person moves it out of a `waiting-for` status or `paused`, by telling a session or by editing the file, with one exception: from a paused item's `revisit:` date on, `/work` does (see Revisit dates). The yes at `waiting-for-sign-off` is said in a session, because Claude merges on the spot.
- **Pausing:** Claude pauses or unpauses an item only when the person says so, with these exceptions:
  - A blocker sends the item to `paused` with a `**Blocked:**` note saying what stopped the step and what was tried. Blockers include a test that keeps failing after two or three fixes, a build that needs another project's change first, and a question the project's rules say only the person can answer that comes up after planning or was never answered. The work skill lists the rest.
  - An item whose work has to wait for a known date is written at `paused` with a `revisit:` date.
  - `/work` takes a paused item up again from its `revisit:` date on.
- **Revisit dates:** a paused item's `revisit: YYYY-MM-DD` line says when to look at it again.
  - **From that date on,** the date itself included, the item counts as `ready-to-investigate`, and `/work` picks it up like any other. Its Investigate step checks whether the reason the item was paused still holds, and the item goes to `waiting-for-review` either way. The person decides what's next, which may be pausing it again with a new date; Claude doesn't move the date on its own.
  - **A paused item with a claim** isn't picked up, whatever its date, until the claim comes off: either its step is still running, or the claim is stale and the person releases it.
  - **Who sets one:** the person, by telling a session ("pause this until March 2", "come back to it in 30 days") or by editing the file. Claude adds one on its own when the wait is for a known date or length of time, for example a check that needs 30 days of logs, and says in the item why that date: in the Why of a new item, or in the `**Blocked:**` note of a blocked one.
  - **Work the date out with a command,** never by hand: `date +%F` for today, and `date -v+30d +%F` on macOS or `date -d '+30 days' +%F` on Linux for 30 days ahead (`-v+1m` or `'+1 month'` for a month). A date given without a year is the next one to come.
  - **Taking it off:** whoever moves the item out of `paused` removes the `revisit:` line, including `/work` when it claims the item.
  - **A `revisit:` that isn't a `YYYY-MM-DD` date** counts as no date. Lists show it as written, so the person can fix it.
- **Paused mid-step:** if the person pauses an item while a step runs, the step finishes and the item stays `paused`.
- **A stale claim** (a session that died mid-step) is released when the person says so: the claim lines come off, and the status goes back to that step's `ready-to` status, or to whatever the person names. The `session-id` lets them resume the dead session first.
- **Deleting an item that has an open build** (one with a `**Branch:**` section, or a worktree under `.claude/worktrees/` named for its slug, which a blocked build can leave): ask first, then remove its worktrees and branches, locally and on the remote. Deleting a branch from the remote is a push, so it follows the project's commit process.

## Working on an item

### The starting point

An item only changes on main, so before claiming an item, check the repo that holds the backlog:

- The main folder has `main` (the repo's default branch) checked out.
- `git fetch` works, and `git rev-list --count main..origin/main` prints 0. Use the repo's own names if its default branch or its remote is named differently. A repo with no remote skips this and uses its local main.

Run these as a command of their own, with nothing after them that changes anything, so a failure stops you before any change. If one fails, say what failed: the branch that's checked out, how many commits main is behind, or the fetch's error (for example "Permission denied (publickey)"). Then stop without claiming the item, changing it or committing: a commit now would land on the other branch, or leave main both ahead of and behind its remote. Never pull or switch branches yourself. The person sorts it out.

### Claiming

Any session that starts work on an item claims it, so `/work` and other sessions leave it alone:

1. Check the starting point, then read the item's `status:` line again, in case it changed.
2. Write the in-progress status (`investigating`, `planning` or `building`) and the claim lines, each value on its own so it copies cleanly:
   ```
   claimed-by: <session name>
   session-id: <full session ID>
   ```

Get both with one command:

```bash
f=$(ls ~/.claude/projects/*/"$CLAUDE_CODE_SESSION_ID".jsonl 2>/dev/null | head -1); n=$(grep -h '^{"type":"custom-title"' "$f" 2>/dev/null | tail -1 | sed 's/.*"customTitle":"\([^"]*\)".*/\1/'); [ -n "$n" ] || n=$(grep -h '^{"type":"ai-title"' "$f" 2>/dev/null | tail -1 | sed 's/.*"aiTitle":"\([^"]*\)".*/\1/'); echo "session-id: $CLAUDE_CODE_SESSION_ID"; echo "name: $n"
```

- The name is the one the person gave the session (with `/rename` or `--name`), else the title Claude Code gave it. When the person typed `/project-docs:work <item>`, the plugin's hook has already named the session after the item's slug.
- Always write `claimed-by:`: it's the line `/work` and backlog-scan look for. With no name, write `claimed-by: unnamed session`. With no ID either, leave out `session-id:` and add the date and time: `claimed-by: unnamed session, 2026-03-02 14:10`.
- The claim lines come off when the step ends.

### In a regular session

- **Where the project's rules say every change starts as a backlog item:** when work starts and no item covers it, write one with the person as requester, `status: planning`, claimed by this session, and plan it with the person. Investigating is skipped, since the person is there. Builds still go on a branch in a worktree, as the work skill describes.
- **Taking up an existing item:** claim it at its current step.
- **A question only the person can answer** is asked in the chat.

### The person's yes or send-back

Said in any session:
- Set the status they chose, write their notes under `**Feedback:**` with the date, remove any claim lines, and commit the item on main (see Committing on main). Go on to the next step only if they say to; `/project-docs:work <item>` does it.
- **Pausing with a date** writes the `revisit:` line, and **moving an item out of `paused`** removes it (see Revisit dates).
- **At plan approval,** write the person's answer to each "Needs your yes" line beside that line in the plan, and commit the plan with the item. The build won't start without them.
- **The yes at `waiting-for-sign-off`** starts the merge, which is the work skill's: invoke it, without writing anything to the item first, since the merge deletes it.
- **A yes to a fix a `**Blocked:**` note proposes:** invoke the work skill. Some fixes go straight on main.

### Project history on main

- The item, the plan and the process notes are written in the main folder and committed on main. A build's code, and the docs that describe it, go on its branch.
- In a project split into a private and a shared repo, the history is in the private repo even when the code is in the shared one.

### Committing on main

- In a regular session, check the starting point first. If it fails now, leave the changes uncommitted, say so, and wait for the person.
- Through the project's own commit process:
  - **A commit skill** (one the project or the person set up, such as `/commit`): invoke it with the Skill tool, and tell it which files are this change's. Reading its file and following it by hand skips steps.
  - **Otherwise,** the commit rules in the project's CLAUDE.md. With none, commit only the item's files, with a message naming the item.
- Without a commit skill, name the files yourself: `git add -- <paths>`, then `git commit -m "<message>" -- <paths>` (a new file has to be added before `git commit -- <path>` sees it). That way a file another session staged in the same main folder isn't swept in. Never unstage another session's file.

## In this project

- **Something comes up that should wait** (a gap in the code, a bug outside the task, a feature set aside to keep the scope down): ask in one line whether to add it to the backlog. If yes, draft the item, show it, and write the file only after the person signs off.
- **The person asks for an item, or says to come back to something later:** write it without a draft, then show what you wrote, so they can ask for changes.
- **Work that waits for a date** ("check the logs again in 30 days"): write the item at `paused` with a `revisit:` date, and say why that date in Why. The two rules above still say whether to draft it first.
- **Starting a new plan or project:** list the file names in `backlog/`, read the items whose names look related, and ask whether to include them in the plan. If none look related, you can say in a few words that you checked and none relate, but don't list the items.
  - **An item the person wants included** is folded in. When the plan is for an item, the related item's text moves into it, and its own file is deleted on main. Otherwise the plan covers it, and its file is deleted with the work, as in "Finishing an item".
- **Finishing an item:**
  - **Built on a branch:** the work skill deletes the item on main after the merge, not in the fix's own commit.
  - **Otherwise,** delete its file as part of the same work. When the backlog is committed and is in the same repo as the fix, the deletion goes in the same commit as the fix. In a split project the fix and the item can be in different repos, and an ignored backlog has nothing to commit. Delete the file either way.
  - Commit when the person asks, following the project's own commit rules.
- **Finishing part of an item:** rewrite it to say what's left. Never mark an item done and leave it.
- **An item that's no longer wanted:** delete it when the person says to. If it has an open build, see Statuses.
- **Backlog or process notes:** a process note's Next Steps say how the next session continues the current work. The backlog holds work set aside from it, to come back to later.

## In another project

Its backlog goes where "Where it lives" says, in that project. Go straight to the project named; don't list the folders around it or look through other projects. If you don't know where it is, find it with one `find` for its folder name rather than trying paths. That project's CLAUDE.md isn't in your context, so before choosing the folder, read the CLAUDE.md in the target repo, if there is one, and the one in the folder above it, unless that folder is also above your own repo: then its CLAUDE.md is already in your context. A request meant for a split project's shared repo goes to the backlog in its private repo. Keep the commands few, as "Outside the working folder" says.

- **Your work depends on a change there:** write a request into its backlog without asking first. Then tell the person in one line which project and which file you wrote, and name any `.gitignore` change. Don't commit the file, and don't mention that it's uncommitted. That project's own sessions commit it.
- **You find an issue in its code:** tell the person what you found and ask whether to add it to that project's backlog. If yes, write it the same way.

**Report the problem, and leave the research to that project's agent.** Say what's changing or what you found, and how that project might be affected. Don't trace every place it's affected or design the fix: the project's own agent knows its code and does that. A request starts at `status: ready-to-investigate`, or at `paused` with a `revisit:` date when it can't be looked at before then, with `requested-by:` naming your project as "Item files" says: the top-level folder under the projects folder, not the name of a nested repo.

A good request:

```markdown
---
status: ready-to-investigate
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
