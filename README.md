# project-docs

A Claude Code plugin for maintaining project documentation, keeping a backlog, and reviewing work before it's built or committed:

- **README.md** - What is this and how do I use it (setup, configure, deploy)
- **ARCHITECTURE.md** - How is this designed and why (design, patterns, conventions, file layout)
- **test.md** - How is this tested (the layers of tests, how to run each, who runs the ones that touch real services)
- **process-notes/** - Work history documenting decisions, dead ends, and progress. Each entry is a separate file named `YYYY-MM-DDTHHMM-slug.md`, so writes stay atomic and grep works naturally. The top level holds only the current month's entries; older months are filed into `YYYY-MM/` subfolders and undated entries into `no-date/` each time a new entry is written. Reading recent entries is `find process-notes -name '*.md' -not -path '*/no-date/*' | sort -r | head -3`.
- **backlog/** - Work to come back to later, one file per item named `YYYY-MM-DD-slug.md`, plus a scan that lists the items of every project in your projects folder
- **A/B test docs** - Structured documentation for experiments and tests
- **Plan and code reviews** - A plan reviewer for before you build, and a code reviewer for before you commit, both checking the work against the project's own docs and standards

## Installation

In Claude Code, run:

```
/plugin marketplace add https://github.com/ttorres33/teresa-torres-plugins.git
/plugin install project-docs@teresa-torres-plugins
```

## All skills

| Skill | What it does |
|-------|--------------|
| `/project-docs:process-notes` | Writes a new entry in `process-notes/` for the current session |
| `/project-docs:readme` | Updates README.md: what the project is and how to use it |
| `/project-docs:architecture` | Updates ARCHITECTURE.md: how the project is designed and why |
| `/project-docs:test-doc` | Updates test.md: how the project's tests work and how to run them |
| `/project-docs:all-docs` | Runs process-notes, readme, architecture and test-doc, in that order |
| `/project-docs:backlog` | Keeps the project's `backlog/` folder: work to come back to later, one file per item |
| `/project-docs:backlog-scan` | Lists the backlog items of every project in your projects folder |
| `/project-docs:plan-review` | Reviews a plan before it's built |
| `/project-docs:code-review` | Reviews uncommitted changes before they're committed |
| `/project-docs:ab-test` | Documents an A/B test |
| `/project-docs:convert-flat-process-notes-to-dir` | Converts a legacy `process-notes.md` into the `process-notes/` folder |
| `/project-docs:about` | Explains the plugin, using this README |

Each one also starts when you ask for it in your own words, except `all-docs`, which only runs when you type it.

## Skills

### `/project-docs:about`

Gives a short overview of the plugin and the table of skills above, then offers the details of any skill or the full README.

### `/project-docs:process-notes`

Document current session progress as a new file in `process-notes/`. Creates a comprehensive entry capturing:
- What was accomplished with file references
- Key decisions with rationale and alternatives considered
- Dead ends: what didn't work, why, and what was done instead
- Technical details: files created/modified, dependencies, configs
- Next steps with context for the next session

Entries do not record commit, push, or deploy status. A note is written before the commit and the deploy, so those lines go stale within minutes. The one exception is a deployment that is deliberately on hold, which goes under Questions/Blockers with the reason.

Before writing, the skill tidies the folder. Every entry dated before the current month moves into `process-notes/YYYY-MM/`, and every other `.md` file at the top level (such as the `NNNN-slug.md` entries the converter writes for undated sections) moves into `process-notes/no-date/`. The month comes from the filename, not the file's modification time. Files are renamed, never edited or overwritten; a file whose destination already exists, or whose date is in the future, stays put and is named in the output. The current month's entries stay at the top level, so the folder stays readable as it grows.

Each invocation writes a new file named `YYYY-MM-DDTHHMM-slug.md` at the top level. Existing entry files are never modified — the tidy step moves them, but every write is a new, self-contained entry. If the project still has a legacy flat `process-notes.md`, this skill will refuse to run and tell you to convert first (see below).

### `/project-docs:convert-flat-process-notes-to-dir`

Migrate a project from the legacy single-file `process-notes.md` format to the per-entry `process-notes/` folder format. Run this once per project when you see the process-notes skill refusing to write, or whenever you want to adopt the folder format.

The skill:
- Runs a dry run first and reviews the planned files with their byte sizes, looking for tiny fragments, template-looking titles, or one oversized file, before converting anything
- Splits the flat file on `## ` headings that sit outside fenced code blocks (a `## ` line inside a code block is content, not an entry boundary)
- Promotes `### ` headings to their own entries when they match the file's own `## ` naming convention (`Phase N`, `Session N`, `Entry N`, or `[YYYY-MM-DD]`), rescuing entries that were appended as sub-headings under whatever section came last
- Extracts a date from each heading when possible (handles `[YYYY-MM-DD HH:MM]`, `[YYYY-MM-DD]`, `YYYY-MM-DD:`, `Session: YYYY-MM-DD`, month-name forms like `Nov 17, 2025`, and a fuzzy fallback for unusual formats)
- Drops a heading left with no content of its own, and says so
- Writes each entry as a separate file in `process-notes/`
- Dated entries: `YYYY-MM-DDTHHMM-slug.md`
- Undated entries (phase-based or topic-based): `NNNN-slug.md`, ordinal-prefixed
- Renames the original to `process-notes.md.archive` as a safety net
- Verifies the conversion (file count against the script's own reported count, plus byte count) before reporting success

The converted folder is flat. The next `/project-docs:process-notes` run files the dated entries into `YYYY-MM/` subfolders and the ordinal ones into `no-date/`.

If an earlier conversion produced bad output and the archive is still present, the skill can regenerate the folder from it. See "Re-converting after a bad conversion" in the skill for the preconditions and reset steps.

### `/project-docs:readme`

Update `README.md` to document what the project is and how to use it:
- Project overview and current status
- Installation and dependencies
- Configuration (SSM parameters, environment variables)
- Deployment instructions
- Development workflows

Design and implementation details, including the file layout, belong in ARCHITECTURE.md. When the README holds them, the skill moves them there and links to it.

For tests, the README links to test.md and gives no test commands, so the two can't disagree. A project with no test.md keeps its test commands in the README, and so does a command test.md doesn't have yet.

### `/project-docs:architecture`

Update `ARCHITECTURE.md` to document how the system is designed and why:
- System flow diagrams
- Data model (entities, attributes, indexes)
- API endpoint specs
- Workflow details (Step Functions, etc.)
- Infrastructure resources
- File layout: the key folders and what each holds
- Patterns & conventions to follow when adding new code

A README that already describes the design is a reason to write ARCHITECTURE.md, not to skip it. The details move into ARCHITECTURE.md, and the README keeps a short overview that links to it.

### `/project-docs:test-doc`

Updates test.md, the doc that says how the project's automated tests work:
- The layers of tests (unit tests, local emulators, a deployed stack, smoke tests in production), what each one tests, and how to run it
- How to run one file or one test, and how to see what would run without running anything
- For tests that touch real services: who runs them and when, what a run costs, what it sends, creates or leaves behind, and how to clean up after a failure
- What isn't tested

Claude uses the skill on its own after changing the tests or how they run. A new test in a folder that test.md already describes needs no change, and the skill says "nothing to change".

- **Which file:** a repo can have one test.md per stack. The skill searches the repo for `test.md` and `TEST.md` and updates the one in the nearest folder above the changed tests, or in that folder's `docs/`. When there's none, it creates `test.md` beside the config that runs the tests (the `package.json` or the pytest config), which in a one-stack repo is the root.
- **No lists of tests.** test.md describes the folders and naming patterns, and the test files are the list. Lists, counts and file trees go stale with every test added. The one exception is a table of the tests that cost money or leave something behind, since each of those has to be known before a run.
- **Commands are checked, not run.** The skill checks each command against `package.json` and the test config, and uses the test runner's list-only option (`--listTests` for jest, `--collect-only -q` for pytest) to see which files a command selects. It doesn't run the tests to check the doc.
- **It asks** who runs a deployed suite, or what a run costs, when no file or CLAUDE.md says.
- **An older doc**, with lists of tests, counts, dated changelog lines or sections about things the project doesn't have: after updating it, the skill offers to rewrite it to the new layout, at most once a session, and rewrites only if you say yes.
- **No test.md yet:** the skill creates one when the session changed the tests or you ask for it, including by typing `/project-docs:test-doc`. Otherwise it writes nothing and says in one line that there isn't one. A project with no automated tests gets no test.md.

**Add this to CLAUDE.md.** Nothing else tells Claude to read test.md before touching the tests, so add this to your project's CLAUDE.md, or to the one in the folder that holds your projects:

```
## Tests

Before writing or running tests, read the project's test.md. When you change the tests or how they run, update test.md with the test-doc skill.
```

`/project-docs:plan-review` and `/project-docs:code-review` check test.md too.

### `/project-docs:ab-test <test-name> [file-path]`

Document an A/B test interactively. Creates or updates a structured document capturing:
- Test date
- Hypothesis
- Control and treatment variants (name + description)
- Group assignment (how users are segmented into test/control)
- How success will be measured
- When results will be evaluated
- Results and conclusions (filled in when test completes)

Arguments:
- `test-name` (required): Name of the test. Everything you type is the name, so it can contain spaces and slashes (`pricing page A/B`).
- `file-path` (optional): Where to save. A last word that ends in `.md` or starts with `/`, `./` or `~/` is taken as the file path. Defaults to `./{test-name}.md`, with spaces and slashes turned into hyphens.

### `/project-docs:all-docs`

Runs these four skills in order, even when one finds nothing to change, and ends with a short report of what each one did:
1. `/project-docs:process-notes`
2. `/project-docs:readme`
3. `/project-docs:architecture`
4. `/project-docs:test-doc`

It only runs when you type it; Claude doesn't start it on its own. In a project split across several repos, run the four skills one at a time in the right repo instead, since all-docs writes the process note into the working folder.

### `/project-docs:backlog`

Keeps work to come back to later in a `backlog/` folder, one Markdown file per item. Each file is named `YYYY-MM-DD-slug.md`, so the folder listing shows what each item is and how long it has waited. Claude uses the skill on its own at these moments:

- **Something comes up that should wait** (a gap in the code, a bug outside the task, a feature set aside to keep the scope down): Claude asks whether to add it, drafts the item, and writes it after you sign off.
- **You ask for an item, or say to come back to something later:** Claude writes it without a draft, then shows you what it wrote, so you can ask for changes.
- **Starting a new plan or project:** Claude checks the backlog for related items and asks whether to include them.
- **Finishing an item:** Claude deletes its file as part of the work, so when the backlog is committed, the deletion goes in the same commit as the fix. A partly finished item is rewritten to say what's left. Items are never marked done.
- **The work depends on a change in another project:** Claude writes a request into that project's backlog and tells you where. It doesn't commit the request; that project's own sessions do.
- **Claude finds an issue in another project's code:** Claude tells you what it found and asks whether to add it to that project's backlog.

A request to another project says what's changing or what was found, and how that project might be affected. The research is left to that project's own agent.

**Where the folder goes:** beside the project's process notes. In a project split into a private and a shared repo, that's the private repo, wherever the project's CLAUDE.md says the process notes are. A repo with no process notes keeps it at the root.

**Committed or not:** the backlog is committed only if the process notes are. Where `process-notes/` is gitignored, as in a public repo, `/backlog/` is added to `.gitignore` too. In a repo with no process notes, Claude asks you once. A backlog Claude creates in another project with no process notes is gitignored, the safe default.

**Each item:**

```markdown
---
stack: billing-api
requested-by: storefront
---

# Retry failed invoice emails

**Why:** why this needs doing

**What we know:** what's been found, and how each part was checked

**What needs to change:** when it's known

**Open questions:** if any
```

- Both frontmatter fields are optional. `stack:` names the stack or the part of the repo the item belongs to, so `grep -rl '^stack: billing-api' backlog/` finds all of its items. `requested-by:` names the project that asked.
- An item can be just an `**Investigate:**` line when nothing has been looked into yet.

**Add this to CLAUDE.md.** Most of these moments come up without anyone asking for the skill, so add this to your project's CLAUDE.md, or to the one in the folder that holds your projects:

```
## Backlog

When working through a plan or project, if something comes up that we should return to later, use the backlog skill to capture it in the backlog. You can also add items to other projects' backlogs.
```

`/project-docs:plan-review` and `/project-docs:code-review` check the backlog too.

### `/project-docs:backlog-scan [output-file]`

Lists the backlog items of every project in your projects folder, nested repos included, grouped by project and sorted oldest first. It shows file names only and doesn't open the files.

- **The projects folder** is a plugin setting. You're asked for it when you install the plugin from `/plugin`, and you can set or change it any time with `/plugin configure project-docs`. If it isn't set, the scan asks which folder to use.
- **`output-file` (optional):** also saves the list to this file, as Markdown. What you type counts as a path when it starts with `/`, `./` or `~/` or ends in a file extension; spaces are fine. Without it, the scan writes nothing.
- It lists every dated `.md` file (`YYYY-MM-DD-...md`) in any folder named `backlog`, so a dated file in a `backlog` folder that isn't a backlog would show up too. It skips `node_modules`, `.git`, `.aws-sam`, `.venv` and `.claude` folders (agent worktrees live under `.claude`).

### `/project-docs:code-review`

Reviews uncommitted changes against the project's own docs and standards: README.md, ARCHITECTURE.md, test.md, CLAUDE.md and the plan. It checks:
- Consistency with ARCHITECTURE.md and the plan
- Quality and maintainability
- Error handling coverage
- Test coverage (unit and integration), and whether test.md still describes the layers of tests and how to run each, and covers every test that costs money or leaves something behind. It doesn't expect each test to be listed.
- Security (secrets, least-privilege, input validation, logging hygiene, CORS, injection, dependencies and version pinning)
- Completeness (other changes the plan needs, downstream effects, breaking changes for other projects, and backlog items it finishes, whose files should be gone)
- Documentation (README, ARCHITECTURE.md, test.md), including anything in test.md the changes made untrue

It covers staged edits, unstaged edits and new files, including new files inside new folders.

What you type after the command:
- **A plan file:** the plan the changes carry out. Otherwise it uses the most recently changed plan in `.claude/plans/`, and says so if that plan doesn't match the changes.
- **A repo folder:** review only that repo. Otherwise it reviews every repo with uncommitted changes in the working folder and the folders directly inside it, so it works from a folder that holds several repos.
- **Anything else:** what to focus on, for example `only the error handling`.

### `/project-docs:plan-review`

Reviews a plan before it's built. It checks:
- The plan's claims (paths, line numbers, quotes, counts) against the files
- Consistency with README.md, ARCHITECTURE.md, test.md, `docs/` and CLAUDE.md, including whether the plan's tests go where test.md says, run the way it says, and say who runs the ones that touch real services
- Existing code that already does what a step proposes
- Missing steps (tests, docs, version numbers, affected callers, cleanup)
- Approaches the newest process notes say were already tried
- Unnecessary complexity
- Backlog items the plan should include or finish

Type a plan file to review it. Otherwise it uses the most recently changed plan in `.claude/plans/` of the working folder or of a folder directly inside it. Anything else you type is what to focus on, for example `only step 3`.

### How the two reviewers run

- Each runs as its own subagent on Fable, in the background, so you can keep working. Its findings arrive in the conversation when it finishes, grouped as "Must fix" and "Should fix", with file and line references.
- Each review counts against your usage. A setup that can't use Fable, such as a gateway not configured for it, has these requests refused. Setting `ANTHROPIC_DEFAULT_FABLE_MODEL` to a model you can use makes `fable` mean that model for the session.
- The reviewer doesn't see your conversation. Everything it needs comes from the skill, what you type, and the files.
- Neither reviewer has the Edit or Write tool. Both use the shell only to read: searching with `find` and `grep`, plus git for code-review. Shell commands that change files ask you first, unless your own settings already allow them.
- code-review runs its git commands without asking. Those rules match by pattern, so a few commands that write could match them too, such as `git diff --output=<file>`. The reviewer is told to run only commands that read.

### Claude Code's built-in `/code-review`

Claude Code has its own `/code-review`, a separate bug hunt over your branch's changes. This plugin's review is different: it checks uncommitted changes against your project's own docs and standards. `/project-docs:code-review` always runs this plugin's review.

When you ask Claude to "review the code", it may start the built-in instead. If you prefer this plugin's review, add this to `~/.claude/settings.json`:

```json
{
  "skillOverrides": {
    "code-review": "user-invocable-only"
  }
}
```

With this setting, Claude no longer starts the built-in review on its own, and typing `/code-review` still runs it. Plugin skills aren't affected by `skillOverrides`, so this plugin's review works as before.

## Upgrading from 0.7

- Every command is now a skill with the same name, so `/project-docs:readme`, `/project-docs:code-review` and the rest work as before.
- The `code-reviewer` and `plan-reviewer` agents are gone; they became the `code-review` and `plan-review` skills. If your own instructions or plans start `project-docs:code-reviewer` or `project-docs:plan-reviewer`, use `/project-docs:code-review` or `/project-docs:plan-review` instead.
- `all-docs` now only runs when you type it.
- Three new skills: `backlog`, `backlog-scan` and `test-doc` (see above).
- backlog-scan uses a projects folder setting. If you weren't asked for a projects folder, run `/plugin configure project-docs`.
- `all-docs` now runs `test-doc` as a fourth step.
- code-review no longer expects every test to be listed in test.md. It checks that test.md describes the layers of tests and covers the tests that cost money or leave something behind. plan-review now reads test.md and checks the plan's tests against it.
- In a project with a test.md, the readme skill links to it for tests instead of listing test commands.
- process-notes now pre-approves only the two shell commands it runs (creating `process-notes/` and its tidy script) for the turn it runs, instead of every shell command.

## Migrating Existing Projects

If a project still has a legacy flat `process-notes.md`, the `process-notes` skill will refuse to write and ask you to migrate first. Run:

```
/project-docs:convert-flat-process-notes-to-dir
```

This splits the flat file into per-entry files under `process-notes/` and renames the original to `process-notes.md.archive` as a safety net. Review the dry-run listing it shows before confirming. Once you've confirmed the conversion looks right, you can delete the archive. Keep it until then: it is what a re-conversion rebuilds from.

## When to Use Each

| Scenario | README | ARCHITECTURE | process-notes/ | test.md |
|----------|--------|--------------|---------------|---------|
| Added new feature | Yes (usage) | Maybe (if new pattern) | Yes (how/why) | Maybe (if it adds or changes tests) |
| Added or changed tests | No | No | Yes | Yes, if it adds a kind of test, changes how tests run, or adds one that costs money or leaves something behind |
| Changed deployment | Yes | No | Yes | No |
| New infrastructure | Brief mention | Yes (details) | Yes | No |
| New data model | No | Yes | Yes | No |
| New pattern established | No | Yes | Yes | No |
| Changed API structure | No | Yes | Yes | No |
| Debugged tricky issue | No | No | Yes | No |
| Context window filling up | No | No | Yes | No |

## License

MIT
