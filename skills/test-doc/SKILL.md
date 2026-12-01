---
name: test-doc
description: Updates test.md, the doc that says how a project's automated tests work. It covers the layers of tests, how to run each, who runs the ones that touch real services, what those cost and leave behind, and what isn't tested. Use after changing the tests or how they're run, or when asked to create or update test.md.
allowed-tools: Read, Edit, Write, Glob, Grep
---

# test.md

## What test.md is for

test.md says how a project's automated tests work. Claude reads it before writing or running a test, and so does anyone new to the project. It answers:

- What layers of tests there are (unit tests, local emulators, tests against a deployed stack, smoke tests in production), what each one tests, and how to run it
- How to run one file or one test, and how to see what would run without running anything
- For tests that touch real services: who runs them and when, what they cost, what they send, create or leave behind, and how to clean up after a failure
- What isn't tested, and how it's checked instead

README.md says what the project is and how to use it, ARCHITECTURE.md how it's built, and test.md how it's tested. The other two link to test.md rather than repeating it.

## Which file

A repo can have more than one test.md: a repo that holds several stacks often has one per stack. Find them all with one search of the repo for files named `test.md` or `TEST.md`, skipping `node_modules`, `.aws-sam`, `.venv` and `.git`.

- Update the one that covers the changed tests: the test.md in the nearest folder above them, or in that folder's `docs/`. When tests changed in more than one stack, update each stack's.
- When none covers them, create `test.md` beside the config that runs them: the `package.json` with the test scripts, or the pytest config (`pytest.ini`, `pyproject.toml` or `setup.cfg`). In a repo with one stack, that's the root.

## When to update

- A new kind of test, or a new test folder
- A change to a test command, script or config: the package.json scripts, the jest or pytest config, a script that runs the deployed tests
- A test that costs money, sends or creates something, or needs credentials, added or changed
- A change in who runs a suite, or in the setup steps
- Something becoming tested, or no longer tested
- In an older doc that lists tests or Lambdas (see "An older doc"), a new test or Lambda that its list would include
- A command in the doc that's wrong (see step 3 of "How to update")

## When to create one

Create test.md when the project has automated tests, no test.md covers them, and either this session changed the tests or the person asked for one. The person typing `/project-docs:test-doc` counts as asking; being started by `/project-docs:all-docs` doesn't.

- No automated tests: write nothing, and report "no automated tests".
- Tests but no test.md, when this session didn't change the tests and nobody asked: write nothing. Report in one line that the project has no test.md and that `/project-docs:test-doc` creates one.

To create one, follow "How to update" from step 2, writing the doc from the template below instead of changing an existing one. Leave out the parts step 5 asks about until the person answers.

## When not to update

- A test added to an existing file or folder, following the patterns the doc describes, when the doc doesn't list that folder's tests and the test doesn't cost money, send or create anything, or need credentials
- Test code changed without changing how it's run

Report "nothing to change".

## How to update

1. Find the doc (see "Which file") and read it in full. Read the CLAUDE.md files in your context for rules about tests, such as who runs which ones. Point to those rules rather than restating them.
2. Find what changed: `git status`, `git diff HEAD`, new files (`git ls-files --others --exclude-standard`), the test config and the test scripts.
3. Check every command the doc gives against package.json and the test config. To see which files a command selects, call the test runner itself with its option that lists tests without running them: `--listTests` for jest, `--collect-only -q` for pytest. Don't add the option to a package script or a wrapper script: one that doesn't pass it on runs the tests instead. Don't run any tests to check the doc; the list is enough. (`--collect-only` still imports the test files and any `conftest.py`, so code at the top of those files runs.)
4. Change only the sections the change touches, plus any command step 3 found wrong. If the doc already lists tests or Lambdas, keep the list accurate where the change touches it, but don't start new lists.
5. If the files and CLAUDE.md don't say who runs a test that touches real services, or what a run costs, ask the person in one question, and leave those parts out until they answer. Don't guess.
6. If the doc is in an older style, offer to rewrite it (see "An older doc").
7. Report in one line what changed, or "nothing to change", and the offer if you made one.

### An older doc

Signs of an older style:

- Lists of individual tests or Lambdas (other than the template's "What each file does" table, for tests that cost money or leave something behind), test counts, a file tree of the tests, or a copy of the package.json scripts
- Dated changelog lines
- Sections about things the project doesn't have, such as CI that doesn't run or coverage targets nothing enforces
- Tests that touch real services, with nothing on who runs them or what they cost

After updating such a doc, including fixing a wrong command, offer to rewrite it to the template below, and rewrite only on a yes. Offer at most once in a session: one question, naming each older doc you updated. If you changed nothing, don't offer. A rewrite keeps every fact that's still true (commands, guards, the reasons behind surprising choices) and drops the lists, counts and history.

## Template

Use these sections, in this order. Leave out any the project doesn't have.

```markdown
# Tests

[One paragraph: the test framework, where the tests live, and which tests run without network access or credentials.]

## Test layers

| Layer | What it tests | How to run | When | Needs or costs |
|---|---|---|---|---|
| Unit | [what] | `[command]` | Every change | Nothing |
| Deployed | [what] | `[command]` | After a deploy | [access needed; cost per run] |

## Setup

[Only when it takes more than installing the dependencies.]

## Unit tests

[How to run all of them, one file and one test. How to see what would run without running it. Traps, such as a script that runs everything when given a filter.]

## Deployed tests

[One section like this for each layer that touches real services, such as a deployed stack or production.]

### Who runs them, and when

### What each file does

| File | Runs against | Calls | Leaves behind |
|---|---|---|---|

### What a failure leaves, and how to clean up

### What they refuse to start without

[Guards, such as an environment variable that must be set or a stack name that must match.]

## What isn't tested

[And how it's checked instead, if it is.]

## Writing a new test

[Where it goes, how it's named, the mocking pattern. One short example only when the pattern isn't obvious.]
```

## Guidelines

- **No lists of tests, no counts, no file trees.** They go stale with every test added. Describe the folders and naming patterns, and let the test files be the list. The exception is the "What each file does" table, for tests that cost money or leave something behind: each of those has to be known before a run.
- **Every command checked**, as in step 3 of "How to update". A wrong command in test.md gets copied into every session that reads it.
- **Point to CLAUDE.md rather than restating it.** If a CLAUDE.md already says who runs the deployed tests or how to run one file, refer to it.
- **Say why** for anything surprising, such as a suite left out of the full run or a test that runs only against dev.
- **Only what exists.** No sections for CI that doesn't run, coverage targets nothing enforces, or tests still to come.
- **No history.** No changelog lines; the story of how the tests got this way goes in process notes. A date is fine on a fact that was checked, such as "(checked 2026-03-02)", so the reader knows how old it is.
- **One place for test commands.** README.md and ARCHITECTURE.md link to test.md rather than repeating its commands.
