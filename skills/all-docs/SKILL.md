---
name: all-docs
description: Updates all four project docs in order. Writes a new process note, then updates README.md, ARCHITECTURE.md and test.md.
disable-model-invocation: true
allowed-tools: Skill
---

# Update all project docs

Run all four of these skills, one after another, in this order. Each one decides for itself whether its doc needs a change, and "nothing to change" is a normal result. When one finishes, with or without a change, come back to this list and start the next. Don't stop until all four have run.

1. `/project-docs:process-notes` writes a new process note for the current session.
2. `/project-docs:readme` updates README.md if the project's changes call for it.
3. `/project-docs:architecture` updates ARCHITECTURE.md if the project's changes call for it.
4. `/project-docs:test-doc` updates test.md if the session changed the tests or how they run.

When all four have run, report what each one did, in one line each: the file it wrote or changed, or why it changed nothing. If test-doc offered to rewrite an older test.md, or noted that the project has no test.md, include that in its line.
