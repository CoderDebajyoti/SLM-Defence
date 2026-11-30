"""Unit tests for output overwrite safety in run_qwen_predictions.py."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from evaluation.baselines.run_qwen_predictions import (
    ensure_output_writable,
    parse_args,
    write_predictions,
)


class TestRunQwenPredictionsOverwriteGuard(unittest.TestCase):
    def test_existing_output_without_force_fails_and_preserves_file(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out_path = Path(tmp) / "existing.jsonl"
            original = '{"id": "old_1", "prediction": "keep me"}\n'
            out_path.write_text(original, encoding="utf-8")

            with self.assertRaises(FileExistsError):
                ensure_output_writable(out_path, force=False)
            with self.assertRaises(FileExistsError):
                write_predictions(out_path, [{"id": "new_1", "prediction": "overwrite"}], force=False)

            self.assertEqual(out_path.read_text(encoding="utf-8"), original)

    def test_existing_output_with_force_succeeds(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out_path = Path(tmp) / "existing.jsonl"
            out_path.write_text('{"id": "old_1"}\n', encoding="utf-8")

            rows = [{"id": "new_1", "prediction": "updated"}]
            write_predictions(out_path, rows, force=True)

            loaded = [json.loads(ln) for ln in out_path.read_text(encoding="utf-8").splitlines()]
            self.assertEqual(loaded, rows)

    def test_new_nested_output_path_succeeds_without_force(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out_path = Path(tmp) / "nested" / "dir" / "preds.jsonl"
            rows = [{"id": "syn_1", "prediction": "hello"}]
            write_predictions(out_path, rows, force=False)

            self.assertTrue(out_path.exists())
            loaded = [json.loads(ln) for ln in out_path.read_text(encoding="utf-8").splitlines()]
            self.assertEqual(loaded, rows)

    def test_cli_force_flag(self) -> None:
        args_default = parse_args(["--mode", "base", "--task", "task1"])
        self.assertFalse(args_default.force)
        args_force = parse_args(["--mode", "base", "--task", "task1", "--force"])
        self.assertTrue(args_force.force)


if __name__ == "__main__":
    unittest.main()
