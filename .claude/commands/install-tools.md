---
description: Install the saved GitHub tools (agent-desktop, text-to-cad, craft-anything CLI) and refresh skills
argument-hint: "[all|desktop|cad|craft|skills]"
---

Run `bash scripts/install-tools.sh $ARGUMENTS` from the repository root (default `all`).
The Craft Anything build takes about 10 minutes, so run it in the background and report when it is done.
Afterwards run `agent-desktop --version`, `cad --version` and `craft-anything-cli doctor` (whichever were installed) and
summarise the result in Malay. The humanizer and agent-desktop skills already live in `.claude/skills`.
