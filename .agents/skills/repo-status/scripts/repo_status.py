#!/usr/bin/env python3

import subprocess
import sys
from pathlib import Path


def git(repo: Path, *args: str) -> str:
    result = subprocess.run(
        ["git", "-C", str(repo), *args],
        capture_output=True,
        text=True,
    )
    return result.stdout.strip()


def main() -> int:
    project_root = Path(__file__).resolve().parents[4]
    repos_root = project_root / "repos"

    repos = sorted(
        (
            path
            for path in repos_root.iterdir()
            if path.is_dir() and (path / ".git").exists()
        ),
        key=lambda path: path.name,
    ) if repos_root.is_dir() else []

    print("| Repository | Current branch | Uncommitted changes | Pushed? | Remote ahead? |")
    print("|---|---|---|---|---|")

    for repo in repos:
        branch = git(repo, "branch", "--show-current")
        if not branch:
            branch = f"(detached) {git(repo, 'rev-parse', '--short', 'HEAD')}"

        changes = git(repo, "status", "--porcelain=v1")
        status = "🟠 Yes" if changes else "🟢 No"
        upstream = git(
            repo,
            "rev-parse",
            "--abbrev-ref",
            "--symbolic-full-name",
            "@{upstream}",
        )
        if upstream:
            unpushed = git(repo, "rev-list", "--count", f"{upstream}..HEAD")
            pushed = "🟢 Yes" if unpushed == "0" else f"🟠 No ({unpushed} commits)"
            incoming = git(repo, "rev-list", "--count", f"HEAD..{upstream}")
            remote_ahead = "🟢 No" if incoming == "0" else f"🟠 Yes ({incoming} commits)"
        else:
            pushed = "⚪ Unknown (no upstream)"
            remote_ahead = "⚪ Unknown (no upstream)"

        print(f"| `{repo.name}` | `{branch}` | {status} | {pushed} | {remote_ahead} |")

    return 0


if __name__ == "__main__":
    sys.exit(main())
