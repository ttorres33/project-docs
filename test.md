# Tests

The plugin's one hook (`hooks/name_session.py`, which names the session after a backlog item when the prompt is `/work <item>` or `/project-docs:work <item>`) is tested with Python's standard `unittest`, in `tests/`. The unit tests need no network, no credentials and nothing installed. Checking that Claude Code really applies the name takes a live run, by hand.

## Test layers

| Layer | What it tests | How to run | When | Needs or costs |
|---|---|---|---|---|
| Unit | Which prompts get a name and which get none, how a typed file name or path is cut to the slug, the clean-up of quotes, whitespace and length, input the hook can't use, and the script run end to end (stdout, stderr, exit code) | `python3 -I -B -m unittest discover -s tests -v` from the plugin root | Every change to the hook or its tests | Nothing; under a second |
| Live, headless | That Claude Code turns the hook's output into the session's name, and that the backlog skill's claim reads it | By hand, below | After a change to the hook's output or to `hooks/hooks.json`, and after a Claude Code change to how hooks set titles | API use (see Headless) |
| Live, interactive | The name in the prompt bar after a release | By hand, below | After a release | Nothing |

## Unit tests

From the plugin root:

```bash
python3 -I -B -m unittest discover -s tests -v
```

- **Run it with `/usr/bin/python3` too.** Claude Code runs the hook with whatever `python3` is on the PATH, which can be Apple's Python 3.9.
- **One class or test:** add `-k <name>`, for example `-k TestBadInput`. unittest has no way to list tests without running them; `discover -s tests` searches only `tests/`, so it never reaches `.claude/worktrees/`.
- **`-I` leaves the script's own folder off the import path,** so the test file loads the script by file path (`importlib.util.spec_from_file_location`), never with `import`. `-B` and the test file's `sys.dont_write_bytecode` keep `__pycache__` out of the plugin.
- **Sample prompts are built inside the test file,** never typed into a prompt: with the plugin loaded, the hook would see them and rename the session.
- **How a case runs:** each case goes through `main()` with the hook's JSON on stdin (as bytes) and checks what it printed, that stderr stayed empty, and exit code 0. `TestEndToEnd` runs the script itself as a subprocess, as Claude Code does.

## Live checks

### Headless

Who runs it: whoever changed the hook, by hand. Each run is a real Claude Code session, billed to the account that runs it (about $0.02 for all three on haiku, capped by `--max-budget-usd`).

1. Make a scratch git repo with one backlog item at `waiting-for-review`, so `/work` says it's the person's turn and stops without changing anything.
2. From that repo, run each of these prompts with its own new session ID:
   ```bash
   claude -p "<prompt>" --plugin-dir <plugin folder> --setting-sources project,local --model haiku --max-budget-usd 1 --session-id <new uuid> --output-format stream-json --verbose --include-hook-events
   ```
   - `/project-docs:work <slug>`
   - `/work <slug>`
   - a plain prompt, such as `Reply with the single word OK.`

   `--setting-sources project,local` leaves out your user settings, and with them an installed copy of project-docs, so only the folder's copy loads.
3. Expected:
   - The first two sessions' transcripts (`~/.claude/projects/*/<session id>.jsonl`) each have a `{"type":"custom-title","customTitle":"<slug>",...}` line.
   - The backlog skill's claim command (`skills/backlog/SKILL.md`, Claiming), run with `CLAUDE_CODE_SESSION_ID` set to the first session's ID, prints `name: <slug>`.
   - The plain prompt's transcript has no `custom-title` line, and its `hook_response` event in the output stream has empty `stdout`.

What it leaves behind: the three test sessions' transcripts under `~/.claude/projects/`. Delete the scratch repo afterwards.

### Interactive

After a release: update the plugin with `/plugin`, start a new session, and type `/project-docs:work <item>`. The session's name becomes the item's slug. `/project-docs:work` alone leaves the name as it was.

## What isn't tested

- The process-notes converter (`skills/convert-flat-process-notes-to-dir/scripts/convert.py`) and the tidy script (`skills/process-notes/scripts/tidy.py`) have no automated tests.
- The skills' text has no suite. A change to it is checked with headless runs against scratch repos while it's built.
