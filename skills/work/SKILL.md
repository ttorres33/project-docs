---
name: work
description: Works the backlog one step at a time. Picks the next item whose turn is Claude's (ready to investigate, plan or build, or paused until a date that has come), does that one step, and stops; builds happen on their own branch in a git worktree. Use when asked to work the backlog or a named item, when the person says yes to a build waiting for their sign-off (the yes starts the merge), and when they say yes to a fix that a Blocked note proposes.
argument-hint: "[item]"
---

# Work the backlog

One step per run: investigate, plan or build one item, then stop. The person reviews between steps.

Load the backlog skill first (`project-docs:backlog`, with the Skill tool). It says how items are written, what each status means, and how to claim an item. This skill says how to do each step.

## What to work on

The text given with this skill:

```
$ARGUMENTS
```

- **Empty:** choose the next item (see Choosing).
- **An item** (its file name, its slug, or a path): work that item if it's in a `ready-to` status, or `paused` with a `revisit:` date that's today or earlier and no claim (see Choosing). Otherwise say whose turn it is, which session claimed it, or, for a paused item with a later date, the date it's waiting for, and stop.
- **The person's yes** to an item at `waiting-for-sign-off`, given here or in what they just said: do "After the yes". If several items are waiting and it isn't clear which one they mean, ask.
- **The person's yes to a fix a `**Blocked:**` note proposes:** do "A yes to a proposed fix".

Whether you chose the item or were given it, check the starting point and then claim it, before doing anything else (see "The starting point"). The two yes paths check the starting point too, as their sections say.

## Finding the backlog

Always in the main folder, even when the session is inside a worktree. Print the main folder's path with:

```bash
git worktree list --porcelain | sed -n '1s/^worktree //p'
```

Run it in the repo that holds the backlog; from a split project's parent folder, which isn't a repo, use `git -C <repo> worktree list --porcelain`. The path can contain spaces, so quote it wherever you use it. In a project split into a private and a shared repo, the backlog is in the private repo. The backlog skill's "Where it lives" has the details.

## Choosing

Read today's date and every item's key lines in one command, with the backlog's full path:

```bash
date +%F; grep -H -E '^(status|requested-by|claimed-by|revisit):|^# |^\*\*Blocked:\*\*' <backlog>/[0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9]-*.md
```

Every item has a `# ` title line, so every item shows up, including one with no `status:` line, which counts as `ready-to-investigate`.

Leave out claimed items (a `claimed-by:` line) and any item not in a `ready-to` status, except an unclaimed `paused` item whose `revisit:` date is today or earlier: it counts as `ready-to-investigate` below. `YYYY-MM-DD` dates compare as text, so compare the `revisit:` value with the date the command printed first. A `revisit:` that isn't a `YYYY-MM-DD` date counts as no date. Then pick:

1. Items from the priority requesters first, in the order the setting lists them. The setting:
   ```
   ${user_config.priority_requesters}
   ```
   A comma-separated list of `requested-by` values. If it's empty, or appears here as its literal `${user_config...}` text because it was never saved, there are none. An item with no `requested-by` has no priority.
2. Then `ready-to-build`, then `ready-to-plan`, then `ready-to-investigate`.
3. Then the oldest, by file name.

If nothing is ready, say so and list what's waiting for the person: each `waiting-for-*` and `paused` item with its status, marking the ones with a `**Blocked:**` note. List the paused items whose `revisit:` date is still ahead apart from the rest, as waiting for a date, each with its date. Show a `revisit:` that isn't a date as written, so the person can fix it.

## The starting point

Before claiming the item, check the starting point as the backlog skill's "The starting point" says: in the repo that holds the backlog and, for a build, in every repo the plan changes, since the build branches from each one's main. If a check fails, say so in the chat and stop as it says. The person sorts it out and runs `/work` again. The same check runs before a yes to a proposed fix and before a merge.

## The steps

### Investigate (`ready-to-investigate` → `waiting-for-review`)

- **A paused item whose revisit date has come:** the claim sets `investigating` and removes the `revisit:` line. Start with why the item was paused, from its `**Blocked:**` note, Feedback, Why and What we know, and check whether that still holds. Add the answer to What we know, not as a section of its own, with how you checked it. Carry a Blocked note's reason into it, and any worktree folders the note names, since the note comes off when the step ends. Then answer any open questions as below. The item goes to `waiting-for-review` whether or not the reason still holds: never set a new `revisit:` date in this step.
- Answer the open questions with the permissions you already have. Never deploy, and never change the project's files. Experiments go in the scratchpad. One that needs a copy of the repo uses a throwaway worktree there (`git worktree add --detach <scratchpad folder> main`), removed afterwards.
- Write each answer under its question, with how you checked it. Mark a question only the person can answer as theirs.
- Update What we know and What needs to change.
- No process note. Commit the item on main (see Commits and pushes).

### Plan (`ready-to-plan` → `waiting-for-plan-approval`)

- Read the item and any Feedback.
- Write the plan where the project keeps its plans (its CLAUDE.md may say; otherwise `.claude/plans/`), named after the item's slug. Put the item's path at the top. Besides what will be built, the plan has:
  - **Verification:** the checks that show the build is done, each with its command or what to look at, and the expected result.
  - **Needs your yes:** when the project's rules say something needs the person's answer (adding a dependency, say), one line each. Related backlog items go here too, one line each: whether to fold it into this plan, or, for one with its own plan or build, what the overlap means for this one. The backlog skill asks about them in the chat, but in this skill the person's questions go through the plan and the item. The person answers each line by name when they approve the plan, and the answers are written beside the lines (the backlog skill's "The person's yes or send-back").
- Run plan-review (`project-docs:plan-review`, with the plan's path), fix what it finds, and note in the plan what changed.
- A plan sent back is revised in place, not rewritten as a new one.
- Put the plan's path under `**Plan:**`. No process note: in this skill, your reasoning goes in the plan. Commit the plan and the item on main.

### Build (`ready-to-build` → `waiting-for-sign-off`)

1. **Before any worktree exists:**
   - Every "Needs your yes" line in the plan has a recorded answer, written by you from what the person said or by them by hand. A missing one is a blocker.
   - If the project's rules call for a check before new code is written, run it. If it fails, blocker.
   - Find the test docs of each repo the plan changes: the test.md files covering what the plan changes, plus any at the repo's top folder, or else the README's section on testing. A repo with no test config and no test files has no automated tests: skip the worktree checks there, and say so under Results. A repo with tests but no test doc is a blocker asking for one. "The tests you run," below, are the ones those docs give to Claude.
2. **Make the worktrees.** In each repo the plan changes: add the ignore line if it's missing, and make the worktree, or reuse the one an earlier build of this item left (see Branches and worktrees). Move the session into the one you're working in.
3. **Set it up.** Install exactly what the committed lockfile says, the way the project's docs say, never adding or upgrading a package. If the project's rules don't let you install, blocker. A project with no lockfile installs nothing. Copy in the ignored files the tests need (see Branches and worktrees).
4. **The worktree checks,** in each repo the plan changes, before changing anything (see "The worktree checks").
5. **Build the plan,** reading it from the main folder. Run the tests you run. Run code-review (`project-docs:code-review`), passing the plan's path in the main folder and the worktree as the repo folder: in a public repo the worktree has no copy of the plan, and in a private one its copy can be older than main's. Fix what it finds.
6. **Deploy to dev and run deployed tests** only where the project's rules let you. Otherwise keep the dev deploy and deployed test commands for Results, with the worktree folder to run them from.
7. **Run each Verification check** and keep each result for Results, with the tests you ran and what code-review found.
8. **Commit the code** and the docs that describe it (README, ARCHITECTURE, test.md) on each branch, through the project's commit process.
9. **Leave the worktree.** In the main folder of the repo that holds the backlog, write the process note (the process-notes skill, told that folder), and in the item set `**Branch:**` (the branch and each worktree folder), write `**Results:**`, and set `waiting-for-sign-off`. Commit them on main.

### The worktree checks

A worktree is a full copy of the repo inside the main folder, so anything that searches the main folder can find the worktree's files too. A test runner that does would run every test twice, the second time on the branch's code, and a test suite that costs money would cost twice. These checks run on every build.

**(a) The main folder doesn't pick up the worktree.** For every test command in the repo's test docs, including the ones only the person runs:
- Call the test runner itself with its option that lists tests without running them, as the test-doc skill does. Never go through a package script or wrapper, which may run the tests instead.
- Run it in the main folder, from the folder the doc says, with the same config and arguments the command passes.
- The listing must never download a runner that isn't installed.
- A listed file, or a warning naming a path, under `.claude/worktrees/` means the runner picks the worktree up.
- **A runner with no listing option, or none installed in the main folder:** read its config, its documented search rules, and any note beside the command in the test doc. If they show it won't reach `.claude/worktrees/`, go on. If they show it will, or you can't tell, it counts as picking the worktree up.
- **The fix** makes the runner skip `.claude/worktrees/` under the folder it starts from, everywhere it looks: the tests it runs and any other files it scans, so that no warning names the worktree either. Runs inside a worktree must still find their own tests. A pattern that matches `.claude` anywhere in a path would also hide every test when the runner runs inside the worktree. Work out the fix for the runner the project uses.

**(b) Tests work from the worktree.** Only on a worktree made in this build; a reused one holds the earlier build's code.
- List the tests from inside the worktree the same way, and compare with the main folder's list. Fewer, or none, means the skip isn't tied to the folder the runner starts from.
- Run the tests you run, inside the worktree. If the docs give Claude none, skip this and say so under Results.
- The code is still main's, so a failure means the setup is broken (a package that didn't install, a file git doesn't track, a hard-coded path into the main folder, a path that leaves the repo with `../`), or the test already fails on main. Say which in the note, if you can tell.

Run every check, then raise one blocker covering every failure, with the output and the fix you propose for each.

### A yes to a proposed fix

Two fixes a build's Blocked note can propose go on main, not on a branch, since no build can start without them: a fix the worktree checks ask for, and a missing test doc. Any other blocker is the person's to resolve; they set the status when it's done.

On the person's yes, check the starting point in the repo the fix goes in, then:
1. Make the fix in the main folder. If the person says a runner doesn't reach the worktrees, write that beside its command in the test doc instead. A missing test doc is written with the test-doc skill (`project-docs:test-doc`).
2. Commit it on main through the project's commit process.
3. Run the worktree checks again, from the main folder and from a fresh worktree, set up as Build item 3 says, then remove that worktree and its branch.
4. If they pass, set the item back to `ready-to-build` and remove the `**Blocked:**` note. If they still fail, the item stays `paused`, and the Blocked note is replaced with the new output and what you propose next. Commit the item.

### After the yes

The person's yes at `waiting-for-sign-off`.

1. **Check the starting point** (see "The starting point") in the repo that holds the backlog and every repo the build changed, before merging anything. If one fails, say so in the chat and stop: nothing is merged, and the item stays at `waiting-for-sign-off`. If the session is inside a worktree, leave it (ExitWorktree with `keep`).
2. **Merge** in each repo's main folder, the shared repo first: `git merge --no-ff -m "<message>" <branch>`. The message says what was built, in words that make sense to someone who has only the repo. Where the backlog isn't committed, the message names neither the item nor the branch, since the branch is the item's slug; otherwise the project's own message rules apply. Merge commits are the only commits this skill makes with git directly (this one, and on a conflict the merge of main into the branch): the commit process stages files one by one and can't make a merge, and the branch's own commits already went through it.
3. **Delete the item's file** in the main folder, then **run the project's commit process in every repo that was merged,** so its push rules apply to the merge. In the repo that holds the backlog, it commits the item's deletion. Where there's nothing else to commit (the shared repo of a split project, or a repo whose backlog is ignored), it only pushes, or asks to. The doc skills don't run: the branch's docs were written when it was committed.
4. **Remove the worktree and the branch:** `git worktree remove <folder>` and `git branch -d <branch>`. If the branch was pushed, deleting it from the remote follows the project's commit process too; with none, ask the person.
5. **Tell the person** it's merged and, in a project that deploys, that it's ready for them to deploy.

### On a merge conflict

1. `git merge --abort`.
2. In the worktree, merge main into the branch and resolve the conflicts. Commit that merge with git directly, with a message saying what was resolved.
3. Run the tests again, and code-review focused on the conflicted files. A review of the whole diff would show everything main brought in.
4. Run the project's commit process on the branch. It commits any fix from the tests or the review, and its push rules apply to the branch, which now holds the merge.
5. Leave the worktree. Set `waiting-for-sign-off` again, with a note under Results saying what changed, and commit the item on main.

In a split project, a repo merged before the conflict stays merged, and its push waits: the note says so. At the next yes, its merge has nothing left to do ("Already up to date"), and step 3 runs for it then.

### Ending any step

Read the item's `status:` line again. If the person paused it while the step ran, leave it `paused`. Otherwise write the next status. Remove the claim lines, and any `**Blocked:**` note an earlier run left, since this step got past it (a new blocker replaces it). Commit (with the `.gitignore` line, if you added one, whether or not the step was blocked), and stop. One step per run.

## Blockers

A blocker sends the item to `paused` with a `**Blocked:**` note saying what stopped the step and what was tried (the backlog skill's Statuses). When what it waits for has a known date, it also gets a `revisit:` date (the backlog skill's "Revisit dates"), except in a revisit's Investigate step, which never sets one. Besides the ones there, a build is blocked when:

- a "Needs your yes" line has no recorded answer
- the project's check before new code fails
- a repo the plan changes has tests but no test doc
- the project's rules don't let you install, or it isn't clear which ignored files the tests need
- a worktree check fails

A failed starting-point check isn't a blocker: it stops the step before the claim and leaves the item as it was (see "The starting point"). A blocker is written into the item after leaving the worktree (ExitWorktree with `keep`, if you entered it).

**What happens to the worktrees:**
- A blocker before any code changes (Build, items 1-4) removes every worktree and branch this build made, in every repo. Leave the worktree first (ExitWorktree with `keep`, if you entered it). Then, from the main folder, run `git worktree remove --force <folder>` (nothing in it is work, and test output would make a plain remove refuse) and `git branch -d <branch>` (not `-D`: it refuses if the branch somehow has commits). Then write the item, and say in the note that they were removed.
- A worktree reused from an earlier build is kept.
- A blocker from Build item 5 on keeps the worktrees, with their uncommitted work, and the note names the folders.

## Branches and worktrees

- **Names:** the branch is the item's slug, the part of the file name between the date and `.md` (`2026-03-02-retry-failed-invoice-emails.md` → `retry-failed-invoice-emails`), with no prefix. The worktree is `<repo>/.claude/worktrees/<slug>`. If either name is taken, add `-2` to both. The same names in each repo the build changes.
- **Starting point:** always `main` (the repo's default branch), from the local copy, checked before the claim (see "The starting point").
  - Make the worktree with `git worktree add -b <slug> .claude/worktrees/<slug> main`, from the main folder. Not EnterWorktree with `name`, which branches from the remote's copy of the default branch and misses commits not pushed yet.
- **The ignore line:** if `git check-ignore -q .claude/worktrees/` fails in the main folder, add `/.claude/worktrees/` to `.gitignore` there before making the worktree. It's committed on main when the step ends.
- **Files git ignores that the tests or the deploy need** (an `.env`, local settings): copy them from the main folder, and never commit them. If it isn't clear which, blocker.
- **Moving the session in:** this skill is the instruction to use the EnterWorktree tool with `path`, and ExitWorktree with `keep` to leave.
  - **A build in one repo:** enter its worktree, work, leave.
  - **A build that spans two repos** (a split project): EnterWorktree only reaches a worktree of the repo the session started in, or of a repo nested inside that folder, and once in a worktree it can only switch to another worktree of the same repo. So a session started in the folder that holds both repos leaves one worktree (ExitWorktree `keep`) and enters the other. A session started inside one repo works in the other repo's worktree without entering it: full paths, `git -C <folder>`, and the tools' own folder options.
  - **If the tools aren't available or won't act on this instruction,** work every build the second way: no entering, full paths and folder options throughout.
- **Project history on main, the product on the branch,** as the backlog skill's "Project history on main" says. Each repo the build changes gets its own branch with the same name. Two changes go straight on main: the ignore line, and a fix "A yes to a proposed fix" makes.

## Commits and pushes

- Each step commits its own files when it ends, through the project's own commit process.
  - **A commit skill** (one the project or the person set up, such as `/commit`): invoke it with the Skill tool for every commit this skill makes, except the merge commits, and tell it which files are this step's. Reading its file and following it by hand isn't the same: steps get skipped, such as committing a new request another project wrote into this backlog.
  - **Otherwise,** follow the commit rules in the project's CLAUDE.md. With none, commit only the step's files, with a message naming the item.
- Commits on main follow the backlog skill's "Committing on main", so a file another session staged in the same main folder isn't swept in, and is never unstaged.
- This skill never pushes on its own. Pushing, including deleting a merged branch from the remote, happens as the project's commit process says.
- Where the backlog or the plans are ignored (a public repo), committing them commits nothing, and that's expected.
