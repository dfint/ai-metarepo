---
name: csv-bisect
description: Bisect a large CSV dictionary (such as hardcoded.csv) using a stateful Python helper to isolate a problematic row causing a crash or regression. Use when the user wants to bisect a CSV dictionary or narrow down which translation entry triggers a bug.
---

# CSV Dictionary Bisection

Use `.agents/skills/csv-bisect/scripts/csv_bisect.py` from the metarepository root to bisect a CSV file across turns without passing file paths on every step.

## Commands

Start a new bisection (preserves line `0` as the CSV header unless `--no-header` is passed, and writes raw bytes so CP866 is preserved):

```bash
python3 .agents/skills/csv-bisect/scripts/csv_bisect.py start <input.csv> <output.csv>
```

Record the test outcome for the current slice (no paths required):

```bash
python3 .agents/skills/csv-bisect/scripts/csv_bisect.py good   # did not reproduce
python3 .agents/skills/csv-bisect/scripts/csv_bisect.py bad    # reproduced crash/bug
```

Other commands:

```bash
python3 .agents/skills/csv-bisect/scripts/csv_bisect.py undo    # revert last verdict and rewrite previous slice
python3 .agents/skills/csv-bisect/scripts/csv_bisect.py status  # show current range, slice, and verdict history
python3 .agents/skills/csv-bisect/scripts/csv_bisect.py reset   # remove state file (/tmp/csv_bisect_state.json)
```

Pass `--state <path>` if running multiple independent bisections.

## Executable Patching Loop

1. Confirm the issue reproduces with the full dictionary and disappears with an unpatched executable (`restore_executable`).
2. Run `start <input.csv> <output.csv>` (for example `/tmp/bisect.csv`).
3. On each step, patch the executable with `<output.csv>` (in-place `patch_executable` reads original bytes from the existing `.bak` automatically, so `restore_executable` is not needed between steps):
   - `df_translation_cli patch_executable --source "<exe>" --dictionary <output.csv>`
4. Ask the user to test in-game and run `good` or `bad`.
5. If a single-row confirmation returns `good` (or `saw_bad` never triggers), suspect a multi-row interaction or non-reproducible trigger and use `undo` to inspect earlier ranges.
6. When finished, run `reset` and restore or re-patch the executable as needed.
