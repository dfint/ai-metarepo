---
name: repo-status
description: Automatically show a Markdown table with the branch and uncommitted-code status of every repository cloned under repos/ whenever the user asks to show repository status, branches, dirty working trees, or cloned repositories. Do not require the user to invoke this skill by name.
---

# Cloned repository status

Whenever the user asks about the status or branches of cloned repositories,
immediately run this command from the metarepository root. Do not ask the user
to invoke `/repo-status` separately:

```bash
python3 .agents/skills/repo-status/scripts/repo_status.py
```

The `Pushed?` column compares the current commit with the configured upstream
tracking branch. It uses local Git refs without fetching; if no upstream is
configured, report `Unknown (no upstream)`.

Include the complete command output, including the Markdown table, directly in
the response to the user's original request. Do not merely mention that the
command ran or that the table is available, and do not add headings,
summaries, or follow-up text.
