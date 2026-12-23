"""Tests for hooks/name_session.py, the hook that names the session after a backlog item.

Run from the plugin root: python3 -I -B -m unittest discover -s tests -v

Every sample prompt is built here, inside the test file. Typed into a prompt, the hook would
see it once the plugin is loaded, and rename the session.
"""

import importlib.util
import io
import json
import os
import subprocess
import sys
import unittest
from contextlib import redirect_stderr, redirect_stdout
from unittest import mock

sys.dont_write_bytecode = True

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(os.path.dirname(HERE), "hooks", "name_session.py")
_spec = importlib.util.spec_from_file_location("name_session", SCRIPT)
hook = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(hook)

SLUG = "retry-failed-invoice-emails"
COMMANDS = ("/work", "/project-docs:work")


def payload(prompt):
    """The hook's input as Claude Code sends it, as bytes."""
    return json.dumps({
        "session_id": "00000000-0000-0000-0000-000000000000",
        "transcript_path": "/Users/tester/.claude/projects/x/00000000.jsonl",
        "cwd": "/Users/tester/Code/storefront",
        "permission_mode": "default",
        "hook_event_name": "UserPromptSubmit",
        "prompt": prompt,
    }).encode("utf-8")


def expected_output(name):
    return {"hookSpecificOutput": {"hookEventName": "UserPromptSubmit", "sessionTitle": name}}


class HookCase(unittest.TestCase):
    def run_hook(self, raw):
        """Run main() as Claude Code would. Returns what it printed to stdout."""
        out, err = io.StringIO(), io.StringIO()
        stdin = io.TextIOWrapper(io.BytesIO(raw), encoding="utf-8")
        code = "main() returned without exiting"
        with mock.patch.object(sys, "stdin", stdin), redirect_stdout(out), redirect_stderr(err):
            try:
                code = hook.main()
            except SystemExit as exit_:
                code = exit_.code
        self.assertEqual(code, 0)
        self.assertEqual(err.getvalue(), "", "the hook wrote to stderr")
        return out.getvalue()

    def assertTitle(self, prompt, name):
        text = self.run_hook(payload(prompt))
        if not text.strip():
            self.fail(f"expected sessionTitle {name!r} for {prompt!r}, got no output")
        self.assertEqual(json.loads(text), expected_output(name), f"prompt: {prompt!r}")

    def assertNoTitle(self, prompt=None, raw=None):
        text = self.run_hook(payload(prompt) if raw is None else raw)
        if text:
            self.fail(f"expected no output for {prompt if raw is None else raw!r}, "
                      f"but a name came back: {text!r}")


class TestNames(HookCase):
    """What the person types after the command, and the name it gives the session."""

    ROWS = [
        (SLUG, SLUG),
        ("2026-03-02-" + SLUG, SLUG),
        ("2026-03-02-" + SLUG + ".md", SLUG),
        ("backlog/2026-03-02-" + SLUG + ".md", SLUG),
        ("/Users/tester/Code/storefront/backlog/2026-03-02-" + SLUG + ".md", SLUG),
        ("yes merge it", "yes merge it"),
        ("yes, merge and/or push", "yes, merge and/or push"),
        ("fix the README.md", "fix the README.md"),
    ]

    def test_each_row_with_both_commands(self):
        for command in COMMANDS:
            for typed, name in self.ROWS:
                with self.subTest(command=command, typed=typed):
                    self.assertTitle(f"{command} {typed}", name)

    def test_spaces_around_the_argument(self):
        self.assertTitle(f"/work    {SLUG}   ", SLUG)
        self.assertTitle(f"/project-docs:work\t{SLUG}\t", SLUG)

    def test_only_the_first_line_counts(self):
        self.assertTitle(f"/work {SLUG}\nand then tell me what you found", SLUG)
        self.assertTitle(f"/work {SLUG}\r\nmore", SLUG)

    def test_a_date_only_comes_off_the_front(self):
        self.assertTitle("/work fix-2026-03-02-report", "fix-2026-03-02-report")

    def test_md_only_comes_off_the_end(self):
        self.assertTitle("/work notes.md-cleanup", "notes.md-cleanup")

    def test_a_quoted_file_name(self):
        self.assertTitle('/work "2026-03-02-' + SLUG + '.md"', SLUG)

    def test_a_file_mention(self):
        self.assertTitle("/work @2026-03-02-" + SLUG + ".md", SLUG)
        self.assertTitle("/work @backlog/2026-03-02-" + SLUG + ".md", SLUG)

    def test_a_windows_path(self):
        self.assertTitle("/work backlog\\2026-03-02-" + SLUG + ".md", SLUG)


class TestCleanUp(HookCase):
    """The name is tidied so the claim's claimed-by: line stays readable."""

    def test_tabs_and_repeated_spaces_become_one_space(self):
        self.assertTitle("/work yes \t  merge   it", "yes merge it")

    def test_quotes_are_dropped(self):
        self.assertTitle('/work say "hi" there', "say hi there")
        self.assertTitle('/work "' + SLUG + '"', SLUG)

    def test_backslashes_are_dropped(self):
        self.assertTitle("/work a\\b c", "ab c")

    def test_a_long_name_is_cut_to_80_characters(self):
        self.assertTitle("/work " + "x" * 100, "x" * 80)

    def test_a_cut_name_does_not_end_in_a_space(self):
        typed = "a" * 79 + " " + "b" * 10
        self.assertTitle("/work " + typed, "a" * 79)


class TestNoName(HookCase):
    """Prompts the hook leaves alone: nothing printed, exit 0."""

    def test_the_command_alone(self):
        for prompt in ("/work", "/project-docs:work", "/work   ", "/project-docs:work\t"):
            with self.subTest(prompt=prompt):
                self.assertNoTitle(prompt)

    def test_the_command_alone_on_the_first_line(self):
        self.assertNoTitle(f"/work\n{SLUG}")

    def test_other_commands(self):
        for prompt in ("/workflows x", "/work-x y", "/project-docs:workx y",
                       "/project-docs:work-x y", "/other-plugin:work " + SLUG,
                       "/project-docs:backlog " + SLUG):
            with self.subTest(prompt=prompt):
                self.assertNoTitle(prompt)

    def test_plain_prompts(self):
        for prompt in ("fix the bug in the invoice emails", "please run /work " + SLUG,
                       " /work " + SLUG, ""):
            with self.subTest(prompt=prompt):
                self.assertNoTitle(prompt)

    def test_a_name_that_comes_out_empty(self):
        for prompt in ("/work .md", '/work ""', "/work backlog/", '/work "  "'):
            with self.subTest(prompt=prompt):
                self.assertNoTitle(prompt)


class TestBadInput(HookCase):
    """Input the hook can't use: nothing printed, nothing on stderr, exit 0."""

    def test_each(self):
        cases = [
            b"not json",
            b"",
            b"[]",
            b"null",
            b'"/work ' + SLUG.encode() + b'"',
            b"\xff\xfe/work x",
            json.dumps({"hook_event_name": "UserPromptSubmit"}).encode(),
            json.dumps({"prompt": 5}).encode(),
            json.dumps({"prompt": None}).encode(),
            json.dumps({"prompt": ["/work " + SLUG]}).encode(),
        ]
        for raw in cases:
            with self.subTest(raw=raw):
                self.assertNoTitle(raw=raw)


class TestEndToEnd(unittest.TestCase):
    """The script itself, run as Claude Code runs it."""

    def run_script(self, raw):
        result = subprocess.run([sys.executable, "-I", "-B", SCRIPT], input=raw,
                                capture_output=True, timeout=30)
        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stderr, b"", "the hook wrote to stderr")
        return result.stdout

    def test_a_name(self):
        out = self.run_script(payload("/project-docs:work 2026-03-02-" + SLUG + ".md"))
        if not out.strip():
            self.fail(f"expected sessionTitle {SLUG!r}, got no output")
        self.assertEqual(out.decode("utf-8").count("\n"), 1, "more than one line printed")
        self.assertEqual(json.loads(out), expected_output(SLUG))

    def test_no_name(self):
        for raw in (payload("fix the bug"), payload("/work"), b"not json", b"\xff\xfe"):
            with self.subTest(raw=raw):
                self.assertEqual(self.run_script(raw), b"")


if __name__ == "__main__":
    unittest.main()
