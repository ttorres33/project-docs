---
name: backlog-scan
description: Lists the backlog items of every project under the projects folder set in the plugin's settings, nested repos included, by file name and grouped by project. Use when asked what's on the backlogs or for an overview of open work across projects. Pass a file path to also save the list there.
argument-hint: "[output-file]"
---

# Backlog scan

List the backlog items of every project under the projects folder, by file name. Each item is a file named `YYYY-MM-DD-slug.md` in a project's `backlog/` folder, so the names alone say what each item is and how long it has waited. Don't open the files.

## The folder to scan

The projects folder from the plugin's settings:

```
${user_config.projects_folder}
```

If that's empty, or is placeholder text rather than a folder path (it may show that way when the setting was never saved), ask the person which folder to scan, and tell them they can save it with `/plugin configure project-docs` so they aren't asked again. Expand a leading `~` to the home folder.

## Find the items

Run this one command, with the folder written out in full (in quotes if it contains a space):

```
find <folder> \( -name node_modules -o -name .git -o -name .aws-sam -o -name .venv -o -name .claude \) -prune -o -type f -path '*/backlog/*' -name '[0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9]-*.md' -print
```

- It skips git's own `.git` folders, not the repos, so nested repos are still searched.
- It skips `.claude` folders, where agent worktrees are full copies of a repo and would list its items twice.
- It matches only dated `.md` files in a folder named `backlog`. That keeps out other files that sit in such a folder, such as a `SKILL.md`.

## Report

Group the items by the folder that holds each `backlog/`, written relative to the scan folder (for example `clients/acme-private`). Under each project, list its file names sorted by name, which puts the oldest first. Leave out projects with no items. End with one line: how many items in how many projects.

If nothing is found, say so.

## Saving to a file

The text given with this skill:

```
$ARGUMENTS
```

Treat the whole text as a file path only if it reads as one: it starts with `/`, `./` or `~/`, or it ends in a file extension such as `.md`. Paths can contain spaces. If it's a path, also write the report there as Markdown and say where. If the file already exists, ask before overwriting it.

Otherwise the text isn't a path. It may be a question about the backlogs, which you can answer from the list. Write nothing.
