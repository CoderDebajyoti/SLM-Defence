"""Deterministic exact-match evaluator for Task 1 (Context-Aware Acronym Expansion)."""

from __future__ import annotations

import argparse
import csv
import json
import re
from pathlib import Path
from typing import Any

DEFAULT_TEST_PATH = Path("data/test/task1_test.jsonl")
DEFAULT_BASE_PRED_PATH = Path("evaluation/results/base_task1_predictions.jsonl")
DEFAULT_FINETUNED_PRED_PATH = Path("evaluation/results/finetuned_task1_predictions.jsonl")
DEFAULT_METRICS_OUT = Path("evaluation/results/task1_metrics.json")
DEFAULT_CSV_OUT = Path("evaluation/results/task1_detailed_results.csv")


def load_jsonl_by_id(path: Path) -> tuple[dict[str, dict[str, Any]], list[str]]:
    """Load JSONL records keyed by 'id' and report any duplicate/invalid lines."""
    if not path.exists():
        raise FileNotFoundError(f"Required file not found: {path}")

    records: dict[str, dict[str, Any]] = {}
    errors: list[str] = []
    with path.open(encoding="utf-8") as f:
        for line_no, raw in enumerate(f, start=1):
            stripped = raw.strip()
            if not stripped:
                continue
            try:
                rec = json.loads(stripped)
            except json.JSONDecodeError as exc:
                errors.append(f"{path.as_posix()}:{line_no}: invalid JSON ({exc})")
                continue
            rid = rec.get("id")
            if not isinstance(rid, str) or not rid.strip():
                errors.append(f"{path.as_posix()}:{line_no}: missing or invalid 'id'")
                continue
            if rid in records:
                errors.append(f"{path.as_posix()}:{line_no}: duplicate id '{rid}'")
                continue
            records[rid] = rec
    return records, errors


def extract_predicted_expansion(prediction: str, acronym: str) -> str:
    """Extract the predicted expansion string from common SLM response formats."""
    if not isinstance(prediction, str) or not prediction.strip():
        return ""

    text = prediction.strip()
    # Strip trailing Meaning: section if present
    first_block = re.split(r"\bMeaning\s*:", text, maxsplit=1, flags=re.IGNORECASE)[0].strip()
    lines = [ln.strip() for ln in first_block.splitlines() if ln.strip()]
    if not lines:
        return ""
    first_line = lines[0]

    # 1. Explicit "Expansion: ..."
    m = re.match(r"^(?:Official\s+)?Expansion\s*:\s*(.+)$", first_line, flags=re.IGNORECASE)
    if m:
        return m.group(1).strip()

    # 2. "ACRONYM = ..." / "ACRONYM - ..." / "ACRONYM: ..."
    m = re.match(
        r"^[A-Za-z0-9&./-]{2,16}\s*(?:=|:|-|–|—)\s*(.+)$",
        first_line,
    )
    if m:
        return m.group(1).strip()

    # 3. "<ACRONYM> stands for ..." / "expands to ..." / "refers to ..."
    m = re.search(
        rf"(?:\b{re.escape(acronym)}\b|[A-Za-z0-9&./-]{{2,16}})\s+"
        r"(?:stands\s+for|expands\s+to|refers\s+to|means)\s+(.+?)(?:[.;\n]|$)",
        first_block,
        flags=re.IGNORECASE,
    )
    if m:
        return m.group(1).strip()

    # 4. Short standalone expansion line (no prose sentence markers)
    if len(first_line.split()) <= 12 and not first_line.lower().startswith("meaning"):
        return first_line

    return ""


def normalize_expansion(text: str) -> str:
    """Normalize expansion for strict exact-match comparison (no fuzzy matching)."""
    if not text:
        return ""
    norm = text.lower()
    norm = re.sub(r"[-–—−]+", " ", norm)
    norm = re.sub(r"\s+", " ", norm).strip()
    norm = norm.strip(".,;:!?'\"()[]{}")
    norm = re.sub(r"\s+", " ", norm).strip()
    return norm


def _compute_subset_metrics(rows: list[dict[str, Any]]) -> dict[str, Any]:
    total = len(rows)
    correct = sum(1 for r in rows if r["exact_match"])
    acc = round((100.0 * correct / total), 2) if total > 0 else 0.0
    return {
        "total": total,
        "correct": correct,
        "accuracy_pct": acc,
    }


def evaluate_model(
    label: str,
    test_records: dict[str, dict[str, Any]],
    pred_path: Path,
) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    """Evaluate one prediction file against all test records."""
    pred_records, load_errors = load_jsonl_by_id(pred_path)
    test_ids = set(test_records.keys())
    pred_ids = set(pred_records.keys())

    missing_ids = sorted(test_ids - pred_ids)
    extra_ids = sorted(pred_ids - test_ids)

    detailed_rows: list[dict[str, Any]] = []
    parse_errors: list[str] = []
    model_names: set[str] = set()

    for tid in sorted(test_ids):
        t_rec = test_records[tid]
        p_rec = pred_records.get(tid)
        expected = str(t_rec["expected_expansion"])
        ambiguity_flag = bool(t_rec["ambiguity_flag"])
        acronym = str(t_rec["acronym"])

        if p_rec is None:
            model_name = label
            predicted_raw = ""
            exact_match = False
            parse_errors.append(f"{tid}: missing prediction")
        else:
            model_name = str(p_rec.get("model_name") or label)
            model_names.add(model_name)
            raw_pred_text = p_rec.get("prediction", "")
            predicted_raw = extract_predicted_expansion(raw_pred_text, acronym)
            if not predicted_raw:
                parse_errors.append(f"{tid}: unextractable expansion")
            norm_pred = normalize_expansion(predicted_raw)
            norm_exp = normalize_expansion(expected)
            exact_match = bool(norm_pred) and (norm_pred == norm_exp)

        detailed_rows.append(
            {
                "id": tid,
                "acronym": acronym,
                "ambiguity_flag": ambiguity_flag,
                "expected_expansion": expected,
                "predicted_expansion": predicted_raw,
                "exact_match": exact_match,
                "model_name": model_name,
            }
        )

    ambig_rows = [r for r in detailed_rows if r["ambiguity_flag"]]
    unambig_rows = [r for r in detailed_rows if not r["ambiguity_flag"]]

    summary = {
        "model_label": label,
        "model_name": sorted(model_names)[0] if len(model_names) == 1 else sorted(model_names),
        "prediction_file": pred_path.as_posix(),
        "evaluated_count": len(detailed_rows),
        "overall": _compute_subset_metrics(detailed_rows),
        "ambiguous": _compute_subset_metrics(ambig_rows),
        "unambiguous": _compute_subset_metrics(unambig_rows),
        "data_errors": {
            "load_errors": load_errors,
            "missing_test_ids": missing_ids,
            "extra_prediction_ids": extra_ids,
            "unextractable_or_missing_predictions": parse_errors,
        },
    }
    return summary, detailed_rows


def main() -> None:
    parser = argparse.ArgumentParser(description="Evaluate Task 1 base and fine-tuned predictions.")
    parser.add_argument("--test-path", type=Path, default=DEFAULT_TEST_PATH)
    parser.add_argument("--base-preds", type=Path, default=DEFAULT_BASE_PRED_PATH)
    parser.add_argument("--finetuned-preds", type=Path, default=DEFAULT_FINETUNED_PRED_PATH)
    parser.add_argument("--metrics-out", type=Path, default=DEFAULT_METRICS_OUT)
    parser.add_argument("--csv-out", type=Path, default=DEFAULT_CSV_OUT)
    args = parser.parse_args()

    test_records, test_load_errors = load_jsonl_by_id(args.test_path)
    if test_load_errors:
        raise ValueError(f"Invalid test dataset records: {test_load_errors}")

    base_summary, base_rows = evaluate_model("base", test_records, args.base_preds)
    ft_summary, ft_rows = evaluate_model("finetuned", test_records, args.finetuned_preds)

    metrics_payload = {
        "test_file": args.test_path.as_posix(),
        "total_test_examples": len(test_records),
        "ambiguous_examples": sum(1 for r in test_records.values() if r["ambiguity_flag"]),
        "unambiguous_examples": sum(1 for r in test_records.values() if not r["ambiguity_flag"]),
        "models": {
            "base": base_summary,
            "finetuned": ft_summary,
        },
    }

    args.metrics_out.parent.mkdir(parents=True, exist_ok=True)
    args.metrics_out.write_text(json.dumps(metrics_payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    args.csv_out.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = [
        "id",
        "acronym",
        "ambiguity_flag",
        "expected_expansion",
        "predicted_expansion",
        "exact_match",
        "model_name",
    ]
    with args.csv_out.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for row in base_rows + ft_rows:
            writer.writerow(row)

    print(json.dumps(metrics_payload, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
