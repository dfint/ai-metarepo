#!/usr/bin/env python3
"""Unit tests for csv_bisect.py."""

from __future__ import annotations

import contextlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import csv_bisect


class CsvBisectTest(unittest.TestCase):
    def run_cli(self, state_path: Path, *args: str) -> str:
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            code = csv_bisect.main(["--state", str(state_path), *args])
        self.assertEqual(0, code)
        return buf.getvalue()

    def test_bisect_finds_single_culprit_in_lower_and_upper_halves(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            input_csv = root / "input.csv"
            output_csv = root / "output.csv"
            state_path = root / "state.json"

            rows = [b"orig,trans\n"] + [f"key{i},val{i}\n".encode("ascii") for i in range(1, 10)]
            input_csv.write_bytes(b"".join(rows))

            for target_line in (1, 5, 9):
                target_bytes = rows[target_line]
                self.run_cli(state_path, "start", str(input_csv), str(output_csv))
                while True:
                    state = json.loads(state_path.read_text(encoding="utf-8"))
                    if state["done"]:
                        break
                    sliced = output_csv.read_bytes()
                    verdict = "bad" if target_bytes in sliced else "good"
                    out = self.run_cli(state_path, verdict)
                state = json.loads(state_path.read_text(encoding="utf-8"))
                self.assertTrue(state["done"])
                self.assertTrue(state["saw_bad"])
                self.assertEqual(target_line, state["lo"])
                self.assertIn(f"line {target_line}", out)
                self.run_cli(state_path, "reset")

    def test_preserves_cp866_bytes_and_header(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            input_csv = root / "cp866.csv"
            output_csv = root / "slice.csv"
            state_path = root / "state.json"

            header = b"original,translation\r\n"
            row1 = b'"sound","' + "звук".encode("cp866") + b'"\r\n'
            row2 = b'"other","' + "тест".encode("cp866") + b'"\r\n'
            input_csv.write_bytes(header + row1 + row2)

            self.run_cli(state_path, "start", str(input_csv), str(output_csv))
            self.assertEqual(header + row1, output_csv.read_bytes())

            out = self.run_cli(state_path, "bad")
            self.assertIn("Found culprit at line 1", out)
            self.assertIn("звук", out)

    def test_undo_and_multiline_interaction_warning(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            input_csv = root / "input.csv"
            output_csv = root / "output.csv"
            state_path = root / "state.json"

            rows = [b"orig,trans\n", b"a,1\n", b"b,2\n", b"c,3\n", b"d,4\n"]
            input_csv.write_bytes(b"".join(rows))

            self.run_cli(state_path, "start", str(input_csv), str(output_csv))
            self.assertEqual(b"orig,trans\na,1\nb,2\n", output_csv.read_bytes())

            # Simulate accidental 'bad' then 'undo'
            self.run_cli(state_path, "bad")
            self.assertEqual(b"orig,trans\na,1\n", output_csv.read_bytes())
            self.run_cli(state_path, "undo")
            self.assertEqual(b"orig,trans\na,1\nb,2\n", output_csv.read_bytes())

            # Now simulate every single slice passing ('good' on all steps)
            self.run_cli(state_path, "good")
            self.run_cli(state_path, "good")
            out = self.run_cli(state_path, "good")
            self.assertIn("No single culprit isolated", out)
            self.assertIn("multiple rows combined", out)

            status_out = self.run_cli(state_path, "status")
            self.assertIn("saw_bad=False", status_out)
            self.assertIn("History:", status_out)


if __name__ == "__main__":
    unittest.main()
