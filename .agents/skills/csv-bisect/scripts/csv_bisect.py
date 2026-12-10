#!/usr/bin/env python3
"""Stateful binary search helper for isolating problematic rows in CSV files."""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path
from typing import Any

DEFAULT_STATE_PATH = Path("/tmp/csv_bisect_state.json")


def read_csv_lines(path: Path) -> list[bytes]:
    """Reads raw lines from a CSV file while preserving exact bytes and line endings."""
    return path.read_bytes().splitlines(keepends=True)


def write_slice(
    lines: list[bytes],
    output_path: Path,
    has_header: bool,
    start: int,
    end: int,
) -> int:
    """Writes header (if any) plus lines[start:end] to output_path and returns row count."""
    chunks: list[bytes] = []
    if has_header and lines:
        chunks.append(lines[0])
    slice_lines = lines[start:end]
    chunks.extend(slice_lines)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_bytes(b"".join(chunks))
    return len(slice_lines)


def format_row_preview(raw: bytes) -> str:
    """Formats a raw CSV line for terminal output across UTF-8 and CP866 files."""
    stripped = raw.rstrip(b"\r\n")
    try:
        return stripped.decode("utf-8")
    except UnicodeDecodeError:
        cp866 = stripped.decode("cp866", errors="replace")
        return f"{cp866} (cp866; raw={stripped!r})"


def next_mid(lo: int, hi: int) -> int:
    """Computes the split index for [lo, hi)."""
    if hi - lo <= 1:
        return hi
    return (lo + hi) // 2


def remaining_steps(lo: int, hi: int, confirming_single: bool) -> int:
    """Estimates remaining bisection steps."""
    if confirming_single:
        return 1
    span = hi - lo
    if span <= 1:
        return 0
    return math.ceil(math.log2(span))


def load_state(state_path: Path) -> dict[str, Any]:
    """Loads bisection state from JSON or exits with a clear message."""
    if not state_path.exists():
        raise SystemExit(f"No active bisection state at {state_path}. Run 'start' first.")
    return json.loads(state_path.read_text(encoding="utf-8"))


def save_state(state_path: Path, state: dict[str, Any]) -> None:
    """Persists bisection state to JSON."""
    state_path.parent.mkdir(parents=True, exist_ok=True)
    state_path.write_text(json.dumps(state, indent=2), encoding="utf-8")


def print_slice_status(state: dict[str, Any], written_rows: int) -> None:
    """Prints the current tested range and estimated remaining steps."""
    test_lo = state["test_lo"]
    test_hi = state["test_hi"]
    lo = state["lo"]
    hi = state["hi"]
    steps_left = remaining_steps(lo, hi, state["confirming_single"])
    mode = "single-row confirmation" if state["confirming_single"] else "bisect"
    print(
        f"Step {state['step']} ({mode}): wrote {written_rows} rows [{test_lo}..{test_hi}) "
        f"to {state['output_path']} (candidate range [{lo}..{hi}), ~{steps_left} steps left)"
    )


def cmd_start(args: argparse.Namespace) -> int:
    """Starts a new bisection session."""
    input_path = Path(args.input_csv).resolve()
    output_path = Path(args.output_csv).resolve()
    if not input_path.is_file():
        raise SystemExit(f"Input CSV not found: {input_path}")

    lines = read_csv_lines(input_path)
    has_header = not args.no_header
    lo = 1 if has_header else 0
    hi = len(lines)
    if hi <= lo:
        raise SystemExit(f"No data rows to bisect in {input_path}")

    confirming_single = (hi - lo) == 1
    test_lo = lo
    test_hi = hi if confirming_single else next_mid(lo, hi)

    state: dict[str, Any] = {
        "input_path": str(input_path),
        "output_path": str(output_path),
        "has_header": has_header,
        "lo": lo,
        "hi": hi,
        "test_lo": test_lo,
        "test_hi": test_hi,
        "confirming_single": confirming_single,
        "done": False,
        "saw_bad": False,
        "step": 1,
        "history": [],
    }
    written = write_slice(lines, output_path, has_header, test_lo, test_hi)
    save_state(args.state, state)
    print_slice_status(state, written)
    return 0


def cmd_verdict(args: argparse.Namespace, is_bad: bool) -> int:
    """Advances bisection state after a 'good' or 'bad' verdict."""
    state = load_state(args.state)
    if state["done"]:
        print("Bisection already finished. Run 'status' to view the result, 'undo' to step back, or 'reset'.")
        return 0

    lines = read_csv_lines(Path(state["input_path"]))
    snapshot = {
        "lo": state["lo"],
        "hi": state["hi"],
        "test_lo": state["test_lo"],
        "test_hi": state["test_hi"],
        "confirming_single": state["confirming_single"],
        "done": state["done"],
        "saw_bad": state["saw_bad"],
        "step": state["step"],
        "verdict": "bad" if is_bad else "good",
    }
    state["history"].append(snapshot)

    if state["confirming_single"]:
        state["done"] = True
        if is_bad:
            state["saw_bad"] = True
            culprit = state["lo"]
            save_state(args.state, state)
            print(f"Found culprit at line {culprit} (1-based {culprit + 1}):")
            print(f"  {format_row_preview(lines[culprit])}")
        else:
            save_state(args.state, state)
            print(
                f"No single culprit isolated: row [{state['lo']}..{state['hi']}) also passed ('good').\n"
                "Possible causes: the issue requires multiple rows combined, or was not triggered.\n"
                "Use 'undo' to step back to an earlier range."
            )
        return 0

    if is_bad:
        state["saw_bad"] = True
        state["hi"] = state["test_hi"]
    else:
        state["lo"] = state["test_hi"]

    lo = state["lo"]
    hi = state["hi"]
    if hi - lo == 1:
        if is_bad and (state["test_hi"] - state["test_lo"] == 1):
            state["done"] = True
            save_state(args.state, state)
            print(f"Found culprit at line {lo} (1-based {lo + 1}):")
            print(f"  {format_row_preview(lines[lo])}")
            return 0
        state["confirming_single"] = True
        state["test_lo"] = lo
        state["test_hi"] = hi
    else:
        state["confirming_single"] = False
        state["test_lo"] = lo
        state["test_hi"] = next_mid(lo, hi)

    state["step"] += 1
    written = write_slice(
        lines,
        Path(state["output_path"]),
        state["has_header"],
        state["test_lo"],
        state["test_hi"],
    )
    save_state(args.state, state)
    print_slice_status(state, written)
    return 0


def cmd_undo(args: argparse.Namespace) -> int:
    """Reverts the last verdict and rewrites the previous slice."""
    state = load_state(args.state)
    history: list[dict[str, Any]] = state["history"]
    if not history:
        raise SystemExit("Nothing to undo (still at step 1).")

    prev = history.pop()
    for key in ("lo", "hi", "test_lo", "test_hi", "confirming_single", "done", "saw_bad", "step"):
        state[key] = prev[key]

    lines = read_csv_lines(Path(state["input_path"]))
    written = write_slice(
        lines,
        Path(state["output_path"]),
        state["has_header"],
        state["test_lo"],
        state["test_hi"],
    )
    save_state(args.state, state)
    print(f"Reverted last '{prev['verdict']}' verdict.")
    print_slice_status(state, written)
    return 0


def cmd_status(args: argparse.Namespace) -> int:
    """Displays current bisection state and verdict history."""
    state = load_state(args.state)
    print(f"Input:  {state['input_path']}")
    print(f"Output: {state['output_path']}")
    print(f"Range:  [{state['lo']}..{state['hi']}), saw_bad={state['saw_bad']}, done={state['done']}")
    if state["done"] and state["saw_bad"] and state["hi"] - state["lo"] == 1:
        lines = read_csv_lines(Path(state["input_path"]))
        culprit = state["lo"]
        print(f"Culprit line {culprit} (1-based {culprit + 1}): {format_row_preview(lines[culprit])}")
    else:
        print(
            f"Current slice (step {state['step']}): [{state['test_lo']}..{state['test_hi']}) "
            f"(~{remaining_steps(state['lo'], state['hi'], state['confirming_single'])} steps left)"
        )
    if state["history"]:
        print("History:")
        for item in state["history"]:
            print(f"  step {item['step']}: [{item['test_lo']}..{item['test_hi']}) -> {item['verdict']}")
    return 0


def cmd_reset(args: argparse.Namespace) -> int:
    """Removes the bisection state file."""
    if args.state.exists():
        args.state.unlink()
        print(f"Removed state file {args.state}")
    else:
        print(f"No state file at {args.state}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    """Builds the CLI argument parser."""
    parser = argparse.ArgumentParser(description="Stateful CSV bisection helper.")
    parser.add_argument(
        "--state",
        type=Path,
        default=DEFAULT_STATE_PATH,
        help=f"Path to state JSON (default: {DEFAULT_STATE_PATH})",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    start_p = sub.add_parser("start", help="Start a new bisection")
    start_p.add_argument("input_csv", help="Path to the full input CSV")
    start_p.add_argument("output_csv", help="Path to write candidate CSV slices")
    start_p.add_argument("--no-header", action="store_true", help="Treat line 0 as a data row")

    sub.add_parser("good", help="Mark the current slice as passing (no crash/bug)")
    sub.add_parser("bad", help="Mark the current slice as failing (reproduced crash/bug)")
    sub.add_parser("undo", help="Revert the last verdict and rewrite the previous slice")
    sub.add_parser("status", help="Show current bisection progress and history")
    sub.add_parser("reset", help="Delete the bisection state file")
    return parser


def main(argv: list[str] | None = None) -> int:
    """Entry point."""
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.command == "start":
        return cmd_start(args)
    if args.command == "good":
        return cmd_verdict(args, is_bad=False)
    if args.command == "bad":
        return cmd_verdict(args, is_bad=True)
    if args.command == "undo":
        return cmd_undo(args)
    if args.command == "status":
        return cmd_status(args)
    if args.command == "reset":
        return cmd_reset(args)
    return 1


if __name__ == "__main__":
    sys.exit(main())
