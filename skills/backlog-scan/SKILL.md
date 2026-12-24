---
name: backlog-scan
description: Lists the backlog items of every project under the projects folder set in the plugin's settings, nested repos included, grouped by whose turn each item is (waiting for the person, in progress, ready for Claude to pick up, or paused until a date) and then by project. Use when asked what's on the backlogs, what's waiting for the person, or for an overview of open work across projects. Pass a file path to also save the list there.
argument-hint: "[output-file]"
---

# Backlog scan

List the backlog items of every project under the projects folder, grouped by whose turn each one is. Each item is a file named `YYYY-MM-DD-slug.md` in a project's `backlog/` folder, so the name says what the item is and how long it has waited, and a few lines at its top say its status, who asked for it, which session is working on it and, for a paused item, when to look at it again. Read only those lines; don't open the files.

## The folder to scan

The projects folder from the plugin's settings:

```
${user_config.projects_folder}
```

If that's empty, or is placeholder text rather than a folder path (it may show that way when the setting was never saved), ask the person which folder to scan, and tell them they can save it with `/plugin configure project-docs` so they aren't asked again. Expand a leading `~` to the home folder.

## Find the items

Run these three commands, with the folder written out in full (in quotes if it contains a space). They can go in one shell call.

Today's date:

```
date +%F
```

The items:

```
find <folder> \( -name node_modules -o -name .git -o -name .aws-sam -o -name .venv -o -name .claude \) -prune -o -type f -path '*/backlog/*' -name '[0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9]-*.md' -print
```

Their status, requester, claim, revisit and blocked lines:

```
grep -rH -E '^(status|requested-by|claimed-by|revisit):|^\*\*Blocked:\*\*' --include='[0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9]-*.md' --exclude-dir=node_modules --exclude-dir=.git --exclude-dir=.aws-sam --exclude-dir=.venv --exclude-dir=.claude <folder>
```

- The find and the grep skip git's own `.git` folders, not the repos, so nested repos are still searched.
- They skip `.claude` folders, where agent worktrees are full copies of a repo and would list its items twice.
- They match only dated `.md` files. Keep only the paths with `/backlog/` in them, which keeps out other files that sit in such a folder, such as a `SKILL.md`, and dated files outside a backlog.
- An item with no `status:` line counts as `ready-to-investigate`.
- A `revisit:` line counts only on a `paused` item. Its date has come when it's today or earlier; `YYYY-MM-DD` dates compare as text. A `revisit:` that isn't a `YYYY-MM-DD` date counts as no date: show it as written, so the person can fix it.

## The priority setting

```
${user_config.priority_requesters}
```

A comma-separated list of `requested-by` values whose items come first, in that order. If it's empty, or is its literal `${user_config...}` text because it was never saved, there are none.

## Report

Four groups, in this order, leaving out any that's empty. Each item goes in the first group that fits, so an item paused while a session still holds its claim is listed once, as waiting for the person, whatever its revisit date:

1. **Waiting for you:** items at a `waiting-for-*` status, and `paused` items with no revisit date or with a claim, each with its status. Mark the ones with a `**Blocked:**` line as blocked.
2. **In progress:** items with a `claimed-by:` line, or at `investigating`, `planning` or `building`, each with its status and the session that claimed it, or "not claimed".
3. **Claude can pick up:** items at a `ready-to` status, or with none, each with its status, and `paused` items whose revisit date has come, shown as "paused, revisit `<date>`". Mark the blocked ones.
4. **Waiting for a date:** `paused` items whose revisit date is still ahead, each with its date. Mark the blocked ones.

Within each group, list the items by the folder that holds each `backlog/`, written relative to the scan folder (for example `clients/acme-private`). Under each project, list items from the priority requesters first, in the setting's order, then the rest by file name, which puts the oldest first. Show an item's `requested-by` when it has one.

End with the counts: items in each group, and how many projects.

If nothing is found, say so.

## Saving to a file

The text given with this skill:

```
$ARGUMENTS
```

Treat the whole text as a file path only if it reads as one: it starts with `/`, `./` or `~/`, or it ends in a file extension such as `.md`. Paths can contain spaces. If it's a path, also write the report there as Markdown and say where. If the file already exists, ask before overwriting it.

Otherwise the text isn't a path. It may be a question about the backlogs, which you can answer from the list. Write nothing.
