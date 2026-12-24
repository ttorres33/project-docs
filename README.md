# project-docs

A Claude Code plugin for maintaining project documentation, keeping a backlog, and reviewing work before it's built or committed:

- **README.md** - What is this and how do I use it (setup, configure, deploy)
- **ARCHITECTURE.md** - How is this designed and why (design, patterns, conventions, file layout)
- **test.md** - How is this tested (the layers of tests, how to run each, who runs the ones that touch real services)
- **process-notes/** - Work history documenting decisions, dead ends, and progress. Each entry is a separate file named `YYYY-MM-DDTHHMM-slug.md`, so writes stay atomic and grep works naturally. The top level holds only the current month's entries; older months are filed into `YYYY-MM/` subfolders and undated entries into `no-date/` each time a new entry is written. Reading recent entries is `find process-notes -name '*.md' -not -path '*/no-date/*' | sort -r | head -3`.
- **backlog/** - Work to come back to later, one file per item named `YYYY-MM-DD-slug.md`, each with a status that says whose turn it is, plus a scan that lists the items of every project in your projects folder
- **/work** - Works the backlog one step at a time: investigates, plans or builds the next item whose turn is Claude's, each build on its own branch in a git worktree, and stops for your review between steps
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
| `/project-docs:backlog` | Keeps the project's `backlog/` folder: work to come back to later, one file per item, each with a status saying whose turn it is |
| `/project-docs:work` | Works the backlog: investigates, plans or builds one item, then stops for your review |
| `/project-docs:backlog-scan` | Lists the backlog items of every project in your projects folder, by whose turn each one is |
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

Keeps work to come back to later in a `backlog/` folder, one Markdown file per item. Each file is named `YYYY-MM-DD-slug.md`, so the folder listing shows what each item is and how long it has waited. Each item has a status that says whose turn it is: Claude's, to investigate, plan or build it, or yours, to review what Claude did. `/project-docs:work` takes the items whose turn is Claude's. Claude uses the backlog skill on its own at these moments:

- **Something comes up that should wait** (a gap in the code, a bug outside the task, a feature set aside to keep the scope down): Claude asks whether to add it, drafts the item, and writes it after you sign off.
- **You ask for an item, or say to come back to something later:** Claude writes it without a draft, then shows you what it wrote, so you can ask for changes.
- **Work that has to wait for a date** ("check the logs again in 30 days"): Claude writes the item at `paused` with a revisit date (see Revisit dates below), drafting it first when the item is Claude's own suggestion.
- **Starting a new plan or project:** Claude checks the backlog for related items and asks whether to include them. An item you want included is folded into the one being planned.
- **You move an item along** (approving it, sending it back with feedback, pausing it, releasing a claim): Claude sets the status, writes your feedback under Feedback with the date, and commits the item.
- **Finishing an item:** an item built on its own branch is deleted when the branch is merged. Otherwise Claude deletes its file as part of the work, so when the backlog is committed, the deletion goes in the same commit as the fix. A partly finished item is rewritten to say what's left. Items are never marked done.
- **The work depends on a change in another project:** Claude writes a request into that project's backlog and tells you where. It doesn't commit the request; that project's own sessions do.
- **Claude finds an issue in another project's code:** Claude tells you what it found and asks whether to add it to that project's backlog.

A request to another project says what's changing or what was found, and how that project might be affected. The research is left to that project's own agent.

**Where the folder goes:** beside the project's process notes. In a project split into a private and a shared repo, that's the private repo, wherever the project's CLAUDE.md says the process notes are. A repo with no process notes keeps it at the root. A session working in a git worktree uses the main folder's backlog, never the worktree's copy.

**Committed or not:** the backlog is committed only if the process notes are. Where `process-notes/` is gitignored, as in a public repo, `/backlog/` is added to `.gitignore` too. In a repo with no process notes, Claude asks you once. A backlog Claude creates in another project with no process notes is gitignored, the safe default.

**Each item:**

```markdown
---
status: ready-to-investigate
requested-by: storefront
stack: billing-api
---

# Retry failed invoice emails

**Why:** why this needs doing

**What we know:** what's been found, and how each part was checked

**What needs to change:** when it's known

**Open questions:** if any
```

- `status:` says whose turn the item is (see the table below). A new item starts at `ready-to-investigate`, except work that has to wait for a date, which starts at `paused` with a `revisit:` date. An item with no `status:` line counts as `ready-to-investigate`.
- `requested-by:` names who asked. A project is named by its top-level folder in your projects folder: a request from `clients/acme-private` says `clients`. You're named by your first name (the first word of your git `user.name`), for an item you asked for. An item Claude suggests and you approve is requested by the project whose agent suggested it.
- `stack:` is optional. It names the stack or the part of the repo the item belongs to, so `grep -rl '^stack: billing-api' backlog/` finds all of its items.
- `revisit:` is optional, and only on a `paused` item: the date, `YYYY-MM-DD`, to look at it again (see Revisit dates below).
- While a session works on an item, the item also has `claimed-by:` (the session's name, or `unnamed session` when it has none) and `session-id:`, so `/work` and other sessions leave it alone. If a session dies mid-step, tell Claude to release the claim. `claude --resume <session-id>` picks the dead session back up first, if you want it.
- Sections are added as the item moves along: Plan, Branch, Results, Feedback, and Blocked when a step was stopped.
- An item can be just an `**Investigate:**` line when nothing has been looked into yet.

**Statuses:**

| Status | Whose turn | What happens next |
|---|---|---|
| `ready-to-investigate` | Claude | `/work` answers the open questions |
| `investigating` | Claude, working on it | |
| `waiting-for-review` | You | you read the answers, then set `ready-to-plan`, send it back with more questions, pause it, or delete it |
| `ready-to-plan` | Claude | `/work` writes a plan |
| `planning` | Claude, working on it | |
| `waiting-for-plan-approval` | You | `ready-to-build`, or back to `ready-to-plan` with feedback |
| `ready-to-build` | Claude | `/work` builds it on its own branch |
| `building` | Claude, working on it | |
| `waiting-for-sign-off` | You | say yes in a session, and Claude merges it into main, deletes the item and removes the branch; or send it back to `ready-to-build` with feedback |
| `paused` | You | nothing picks it up until you set a status, or, with a revisit date, until that date |

- You move an item out of your statuses by telling a session or by editing the file. The one exception is a paused item whose revisit date has come, which `/work` picks up.
- Claude pauses an item on its own in two cases:
  - **A step is blocked:** a test that keeps failing, a change needed in another project first, a question only you can answer. The item gets a Blocked note saying what stopped the step and what was tried.
  - **The work has to wait for a known date or length of time.** The item gets a revisit date.

**Revisit dates.** A paused item can carry `revisit: YYYY-MM-DD`, the day to look at it again.

- **Who sets it:** you, by telling a session ("pause this until March 2", "come back to it in 30 days") or by editing the file. Claude sets one when the wait is for a known date or length of time, such as a check that needs 30 days of logs, and says in the item why that date. Claude works dates out with the `date` command, never by hand.
- **From that date on,** the date itself included, the item counts as `ready-to-investigate`. `/work` checks whether the reason it was paused still holds, writes what it found, and sends the item to you at `waiting-for-review`, even when the reason still holds. Claude never moves the date on its own; you can pause the item again with a new one.
- **A paused item that still has a claim** isn't picked up until the claim comes off.
- **The `revisit:` line comes off** when the item leaves `paused`.
- **A `revisit:` that isn't a `YYYY-MM-DD` date** counts as no date. `/work` and backlog-scan show it as written, so you can fix it.

**Project history on main.** The item, the plan and the process notes are committed on main, from the main folder. A build's code, and the docs that describe it, go on its branch. So before claiming an item or committing one on main, a regular session runs the same starting-point check as `/work` (below): `main` checked out in the main folder, `git fetch` working, main not behind its remote. If a check fails, Claude says so and waits for you.

**Every change as an item.** If your project's rules say every change starts as a backlog item, work you start in a regular session gets an item too: requested by you, starting at `planning`, claimed by that session. You plan it together, and the build still goes on its own branch.

**Add this to CLAUDE.md.** Most of these moments come up without anyone asking for the skill, so add this to your project's CLAUDE.md, or to the one in the folder that holds your projects:

```
## Backlog

When working through a plan or project, if something comes up that we should return to later, use the backlog skill to capture it in the backlog. You can also add items to other projects' backlogs. `/work` works the backlog one step at a time.
```

`/project-docs:plan-review` and `/project-docs:code-review` check the backlog too.

### `/project-docs:work [item]`

Works the backlog one step at a time: investigates, plans or builds one item, then stops for your review. It also starts when you ask Claude to work the backlog, and when you say yes to a build waiting for your sign-off.

- **Which item:** the one you name, if it's Claude's turn; for a paused item whose revisit date is still ahead, it tells you the date. Otherwise the next one: items from your priority requesters first (see backlog-scan below), then `ready-to-build`, `ready-to-plan` and `ready-to-investigate`, then the oldest. Claimed items are skipped. An unclaimed paused item whose revisit date has come counts as `ready-to-investigate` (see Revisit dates). When nothing is ready, it lists what's waiting for you, and apart from those, the paused items waiting for a date.
- **Session name:** when you type the item (`/project-docs:work <item>`, or `/work <item>`), the plugin's hook (see [Hook](#hook)) names the session after it, replacing any name the session had, so the item's `claimed-by:` shows it too. A file name or path is cut to the item's slug, without the date or `.md`; more than one word is used as typed. `/work` with no item keeps the session's name, because Claude picks the item after the hook has run.
- **Investigate:** answers the item's open questions with the permissions Claude already has, without deploying or changing the project's files. For a paused item whose revisit date has come, it first checks whether the reason the item was paused still holds. The item goes to `waiting-for-review`.
- **Plan:** writes a plan named after the item, with a Verification section (the checks that show the build is done) and, where your project's rules say something needs your answer, a "Needs your yes" section. Related backlog items go there too, each asking whether to fold it in, or, for one with its own plan or build, what the overlap means. Runs plan-review. The item goes to `waiting-for-plan-approval`. When you approve the plan in a session, Claude writes your answer beside each "Needs your yes" line; if you approve by editing the files yourself, write the answers in the plan.
- **Build:** works on a branch named after the item (the file name without its date), in a git worktree at `.claude/worktrees/<branch>`, starting from your local `main`. It installs only what the committed lockfile says, runs the tests, runs code-review and each Verification check, commits on the branch through your project's commit process, and writes the results into the item. The item goes to `waiting-for-sign-off`. The code in your main folder isn't touched.
- **Your yes:** Claude merges the branch into main with a merge commit, deletes the item, removes the branch and its worktree, and leaves pushing to your project's commit process. Then you deploy, if the project deploys. A merge conflict is resolved on the branch, retested and sent back to you.
- **Starting point:** before claiming an item, `/work` checks that the main folder has `main` checked out, that `git fetch` works, and that main isn't behind its remote. It checks the repo that holds the backlog and, for a build, each repo the build changes, and it checks again before merging. If a check fails, it says so in the chat and stops without claiming or changing the item. It never pulls or switches branches: you sort it out and run `/work` again.
- **Blocked:** the item goes to `paused` with a note saying why, for example when a "Needs your yes" line has no answer or a worktree check fails. When the note proposes a fix the worktree checks need, or a missing test doc, your yes has Claude make it on main and set the item back to `ready-to-build`. Other blockers are yours to resolve; then you set the status. When what a blocker waits for has a known date, the item also gets a revisit date, and `/work` looks at it again then.
- **Questions only you can answer** go into the item, not the chat, so you answer them when you review it.
- **Pushing** follows your project's commit process. `/work` never pushes on its own.

**Worktrees.** A git worktree is a second checkout of the repo, on its own branch, in its own folder. `/work` puts them in `.claude/worktrees/` and adds `/.claude/worktrees/` to `.gitignore` when it's missing, committing that line on main. Claude Code's own worktrees go in the same folder.

Because the worktree sits inside the project folder, each build checks it before changing anything:

- **Your test runners don't pick it up.** From the main folder, each test command in your test docs lists its tests without running them, and nothing under `.claude/worktrees/` may appear. A runner that searches every folder would otherwise run each test twice, the second time on the branch's code, and a suite that costs money would cost twice.
- **Tests work from the worktree.** In a new worktree, before any change, the tests Claude runs find the same tests as the main folder, and pass.

When a check fails, the build stops and proposes a fix. No build can make that fix, since every build runs these checks first, so after your yes Claude makes it on main. That means a project's first build may stop here. For jest, the fix is `<rootDir>/.claude/worktrees/` in `testPathIgnorePatterns` and `modulePathIgnorePatterns`: a pattern without `<rootDir>` would also hide every test when jest runs inside the worktree. pytest already skips folders whose names start with a dot.

Other tools that search the project folder, such as scripts using `grep -r` or `find`, or checks that run when a session starts, see the worktrees too. Have them skip `.claude/worktrees/` under the folder they start from.

A project with no automated tests skips the checks. A project with tests needs a test doc (test.md, or a testing section in its README), so `/work` knows how to run them.

### `/project-docs:backlog-scan [output-file]`

Lists the backlog items of every project in your projects folder, nested repos included, grouped by whose turn each one is: waiting for you (blocked ones marked), in progress (with the session working on each), ready for Claude to pick up (including paused items whose revisit date has come), and waiting for a date (paused items whose revisit date is still ahead, each with its date). Within each group it lists items by project, priority requesters first, then oldest first. It reads only each item's status, requester, claim, revisit and blocked lines.

- **The projects folder** is a plugin setting. You're asked for it when you install the plugin from `/plugin`, and you can set or change it any time with `/plugin configure project-docs`. If it isn't set, the scan asks which folder to use.
- **Priority requesters** is a plugin setting too: a comma-separated list of `requested-by` values whose items come first, in order, for example `platform, sam`. `/work` picks their items first. Set it with `/plugin configure project-docs`.
- **`output-file` (optional):** also saves the list to this file, as Markdown. What you type counts as a path when it starts with `/`, `./` or `~/` or ends in a file extension; spaces are fine. Without it, the scan writes nothing.
- It lists every dated `.md` file (`YYYY-MM-DD-...md`) in any folder named `backlog`, so a dated file in a `backlog` folder that isn't a backlog would show up too. It skips `node_modules`, `.git`, `.aws-sam`, `.venv` and `.claude` folders (agent worktrees live under `.claude`).

### `/project-docs:code-review`

Reviews uncommitted changes against the project's own docs and standards: README.md, ARCHITECTURE.md, test.md, CLAUDE.md and the plan. It checks:
- Consistency with ARCHITECTURE.md and the plan
- Quality and maintainability
- Error handling coverage
- Test coverage (unit and integration), and whether test.md still describes the layers of tests and how to run each, and covers every test that costs money or leaves something behind. It doesn't expect each test to be listed.
- Security (secrets, least-privilege, input validation, logging hygiene, CORS, injection, dependencies and version pinning)
- Completeness (other changes the plan needs, downstream effects, breaking changes for other projects, and backlog items it finishes, whose files should be gone, except an item built on its own branch, which is deleted when the branch is merged)
- Documentation (README, ARCHITECTURE.md, test.md), including anything in test.md the changes made untrue

It covers staged edits, unstaged edits and new files, including new files inside new folders.

What you type after the command:
- **A plan file:** the plan the changes carry out. Otherwise it uses the most recently changed plan in `.claude/plans/`, and says so if that plan doesn't match the changes.
- **A repo folder:** review only that repo. A git worktree counts as a repo, and its backlog is the main folder's. Otherwise it reviews every repo with uncommitted changes in the working folder and the folders directly inside it, so it works from a folder that holds several repos.
- **Anything else:** what to focus on, for example `only the error handling`.

### `/project-docs:plan-review`

Reviews a plan before it's built. It checks:
- The plan's claims (paths, line numbers, quotes, counts) against the files
- Consistency with README.md, ARCHITECTURE.md, test.md, `docs/` and CLAUDE.md, including whether the plan's tests go where test.md says, run the way it says, and say who runs the ones that touch real services
- Existing code that already does what a step proposes
- Missing steps (tests, docs, version numbers, affected callers, cleanup)
- Approaches the newest process notes say were already tried
- Unnecessary complexity
- Backlog items the plan should fold in, and, for a plan written for an item, that it links back to the item, has a Verification section, and lists under "Needs your yes" what your project's rules say needs your answer

Type a plan file to review it. Otherwise it uses the most recently changed plan in `.claude/plans/` of the working folder or of a folder directly inside it. Anything else you type is what to focus on, for example `only step 3`.

### How the two reviewers run

- Each runs as its own subagent on Fable, in the background, so you can keep working. Its findings arrive in the conversation when it finishes, grouped as "Must fix" and "Should fix", with file and line references.
- Each review counts against your usage. A setup that can't use Fable, such as a gateway not configured for it, has these requests refused. Setting `ANTHROPIC_DEFAULT_FABLE_MODEL` to a model you can use makes `fable` mean that model for the session.
- The reviewer doesn't see your conversation. Everything it needs comes from the skill, what you type, and the files.
- Neither reviewer has the Edit or Write tool. Both use the shell only to read: searching with `find` and `grep`, plus git for code-review (`status`, `diff`, `log`, `show`, `ls-files` and `worktree list`). Shell commands that change files ask you first, unless your own settings already allow them.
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

## Hook

The plugin runs one hook, on every prompt you send. It names the session when the prompt is `/work` with an item (see Session name under `/project-docs:work`), and does nothing otherwise.

- It needs `python3`, 3.9 or later, on your PATH. When the command doesn't exist, Claude Code records a non-blocking hook error on each prompt, and the prompt goes through unchanged (checked 2026-12-23; other setups, such as a Mac without Apple's command line tools, weren't checked).
- It sees only the text you typed, so a `/work` command of your own, or from another plugin, also renames the session.
- How it's tested: [test.md](test.md).

## Upgrading from 0.10

- A paused backlog item can now carry a `revisit:` date. From that date on, `/work` picks the item up, checks whether the reason it was paused still holds, and sends it to you for review. See Revisit dates under `/project-docs:backlog`.
- backlog-scan has a fourth group, waiting for a date.
- Existing paused items have no date, so they stay paused until you set a status, as before.

## Upgrading from 0.9

- Typing `/project-docs:work <item>` now names the session after the item. See Session name under `/project-docs:work`, and [Hook](#hook).

## Upgrading from 0.8

- Backlog items now carry a `status:` saying whose turn they are. Existing items have none, which counts as `ready-to-investigate`, so `/work` can pick them up.
- `requested-by:` is now on every item: a project's top-level folder in your projects folder, or your first name. Existing `requested-by` values aren't rewritten.
- New skill, `/project-docs:work` (see above). It builds on branches in git worktrees under `.claude/worktrees/` and adds that folder to `.gitignore`.
- A project's first build may stop at the worktree checks, proposing a fix to a test runner that would pick up the worktree's tests.
- New setting, priority requesters: set it with `/plugin configure project-docs`.
- backlog-scan now groups items by whose turn they are.
- A process note written from inside a worktree goes in the main folder's `process-notes/`.
- code-review treats a worktree as a repo and reads the main folder's backlog.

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
