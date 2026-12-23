"""Name the session after a backlog item when the person types /work <item>.

A UserPromptSubmit hook. Claude Code runs it on every prompt, with the prompt as the person
typed it. When the prompt's first line is `/work <item>` or `/project-docs:work <item>`, it
prints a sessionTitle, which renames the session as /rename does, replacing any name it had.
The backlog skill's claim then records that name in the item's claimed-by: line.

Every other prompt, and any input it can't use, gets no output and exit 0. Plain text on
stdout would go into Claude's context, and exit 2 would block the prompt.

Standard library only, and Python 3.9 or later (Apple's /usr/bin/python3).
"""

import json
import re
import sys

# The command, then spaces or tabs and whatever was typed, or nothing.
COMMAND = re.compile(r"/(?:project-docs:)?work(?:[ \t]+(.*))?\Z")
DATE = re.compile(r"^[0-9]{4}-[0-9]{2}-[0-9]{2}-")
LONGEST = 80


def session_name(prompt):
    """The session name for a prompt, or "" when the prompt isn't /work with an item.

    One word (a slug, a file name, a path, or an @ file mention) is cut to the item's slug: the
    last path part, without a leading `@`, `.md` or a leading date. More than one word is used
    as typed. Either way, `"` and `\\` are dropped, since the claim command reads the name only
    up to the first quote, and whitespace is collapsed, so the claimed-by: line stays on one
    readable line.
    """
    lines = prompt.splitlines()
    match = COMMAND.match(lines[0]) if lines else None
    if not match:
        return ""
    typed = (match.group(1) or "").replace('"', "").strip()
    if typed and not re.search(r"\s", typed):
        typed = re.split(r"[/\\]", typed)[-1]
        if typed.startswith("@"):
            typed = typed[1:]
        if typed.endswith(".md"):
            typed = typed[:-3]
        typed = DATE.sub("", typed, count=1)
    typed = typed.replace("\\", "")
    return " ".join(typed.split())[:LONGEST].strip()


def main():
    # Any failure, of any kind, leaves the prompt alone: no output, exit 0.
    try:
        data = json.loads(sys.stdin.buffer.read().decode("utf-8"))
        prompt = data.get("prompt") if isinstance(data, dict) else None
        name = session_name(prompt) if isinstance(prompt, str) else ""
        if name:
            output = {"hookSpecificOutput": {"hookEventName": "UserPromptSubmit",
                                             "sessionTitle": name}}
            sys.stdout.write(json.dumps(output) + "\n")
            sys.stdout.flush()
    except Exception:
        pass
    return 0


if __name__ == "__main__":
    sys.exit(main())
