"""ROUGE and word-limit evaluator + manual hallucination worksheet generator for Task 2."""

from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path
from typing import Any

from rouge_score import rouge_scorer

DEFAULT_TEST_PATH = Path("data/test/task2_test_v2_candidate.jsonl")
DEFAULT_BASE_PRED_PATH = Path("evaluation/results/base_task2_predictions.jsonl")
DEFAULT_FINETUNED_PRED_PATH = Path("evaluation/results/finetuned_task2_predictions.jsonl")
DEFAULT_METRICS_OUT = Path("evaluation/results/task2_metrics.json")
DEFAULT_REVIEW_CSV_OUT = Path("evaluation/results/task2_manual_review.csv")

MAX_SUMMARY_WORDS = 120
ROUGE_TYPES = ("rouge1", "rouge2", "rougeL")
REVIEW_CSV_COLUMNS = [
    "id",
    "model_name",
    "source_passage",
    "reference_summary",
    "generated_summary",
    "word_count",
    "factual_status",
    "unsupported_claims",
    "reviewer_notes",
]


def count_words(text: str) -> int:
    """Count words consistently using whitespace splitting."""
    if not isinstance(text, str):
        return 0
    stripped = text.strip()
    return len(stripped.split()) if stripped else 0


def load_jsonl_by_id(path: Path) -> dict[str, dict[str, Any]]:
    """Load JSONL records keyed by 'id', failing on missing files, bad JSON, or duplicates."""
    if not path.exists():
        raise FileNotFoundError(f"Required file not found: {path}")

    records: dict[str, dict[str, Any]] = {}
    with path.open(encoding="utf-8") as f:
        for line_no, raw in enumerate(f, start=1):
            stripped = raw.strip()
            if not stripped:
                continue
            try:
                rec = json.loads(stripped)
            except json.JSONDecodeError as exc:
                raise ValueError(f"{path.as_posix()}:{line_no}: invalid JSON ({exc})") from exc

            rid = rec.get("id")
            if not isinstance(rid, str) or not rid.strip():
                raise ValueError(f"{path.as_posix()}:{line_no}: missing or invalid 'id'")
            if rid in records:
                raise ValueError(f"{path.as_posix()}:{line_no}: duplicate id '{rid}'")
            records[rid] = rec
    return records


def validate_id_alignment(
    test_records: dict[str, dict[str, Any]],
    pred_records: dict[str, dict[str, Any]],
    model_label: str,
) -> None:
    """Ensure predictions match every test ID with no missing or extra IDs."""
    test_ids = set(test_records.keys())
    pred_ids = set(pred_records.keys())
    missing = sorted(test_ids - pred_ids)
    extra = sorted(pred_ids - test_ids)
    if missing or extra:
        raise ValueError(
            f"ID mismatch for {model_label}: missing={missing[:5]} (total {len(missing)}), "
            f"extra={extra[:5]} (total {len(extra)})"
        )


def evaluate_model(
    model_label: str,
    pred_path: Path,
    test_records: dict[str, dict[str, Any]],
    scorer: rouge_scorer.RougeScorer,
) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    """Compute ROUGE-1/2/L, word-limit stats, and review rows for one model."""
    pred_records = load_jsonl_by_id(pred_path)
    validate_id_alignment(test_records, pred_records, model_label)

    rouge_totals: dict[str, dict[str, float]] = {
        k: {"precision": 0.0, "recall": 0.0, "fmeasure": 0.0} for k in ROUGE_TYPES
    }
    word_counts: list[int] = []
    within_limit_count = 0
    review_rows: list[dict[str, Any]] = []
    model_names: set[str] = set()

    for rid, test_rec in test_records.items():
        pred_rec = pred_records[rid]
        model_name = str(pred_rec.get("model_name") or model_label)
        model_names.add(model_name)

        reference = str(test_rec.get("reference_summary") or "")
        generated = str(pred_rec.get("prediction") or "")
        source_passage = str(test_rec.get("source_passage") or "")

        scores = scorer.score(reference, generated)
        for metric in ROUGE_TYPES:
            rouge_totals[metric]["precision"] += scores[metric].precision
            rouge_totals[metric]["recall"] += scores[metric].recall
            rouge_totals[metric]["fmeasure"] += scores[metric].fmeasure

        wc = count_words(generated)
        word_counts.append(wc)
        if wc <= MAX_SUMMARY_WORDS:
            within_limit_count += 1

        review_rows.append(
            {
                "id": rid,
                "model_name": model_name,
                "source_passage": source_passage,
                "reference_summary": reference,
                "generated_summary": generated,
                "word_count": wc,
                "factual_status": "",
                "unsupported_claims": "",
                "reviewer_notes": "",
            }
        )

    total = len(test_records)
    exceeding_limit_count = total - within_limit_count
    rouge_summary = {
        metric: {
            "precision": round(rouge_totals[metric]["precision"] / total, 4),
            "recall": round(rouge_totals[metric]["recall"] / total, 4),
            "fmeasure": round(rouge_totals[metric]["fmeasure"] / total, 4),
        }
        for metric in ROUGE_TYPES
    }

    metrics = {
        "model_label": model_label,
        "model_name": sorted(model_names)[0] if len(model_names) == 1 else sorted(model_names),
        "prediction_file": pred_path.as_posix(),
        "evaluated_count": total,
        "rouge": rouge_summary,
        "word_limit_compliance": {
            "max_words": MAX_SUMMARY_WORDS,
            "total_summaries": total,
            "within_limit": within_limit_count,
            "exceeding_limit": exceeding_limit_count,
            "within_limit_pct": round((within_limit_count / total) * 100.0, 2),
            "min_word_count": min(word_counts),
            "max_word_count": max(word_counts),
            "avg_word_count": round(sum(word_counts) / total, 2),
        },
    }
    return metrics, review_rows


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Evaluate Task 2 summarisation predictions.")
    parser.add_argument("--test-file", type=Path, default=DEFAULT_TEST_PATH)
    parser.add_argument("--base-predictions", type=Path, default=DEFAULT_BASE_PRED_PATH)
    parser.add_argument("--finetuned-predictions", type=Path, default=DEFAULT_FINETUNED_PRED_PATH)
    parser.add_argument("--metrics-out", type=Path, default=DEFAULT_METRICS_OUT)
    parser.add_argument("--review-csv-out", type=Path, default=DEFAULT_REVIEW_CSV_OUT)
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    test_records = load_jsonl_by_id(args.test_file)
    scorer = rouge_scorer.RougeScorer(list(ROUGE_TYPES), use_stemmer=True)

    base_metrics, base_rows = evaluate_model("base", args.base_predictions, test_records, scorer)
    finetuned_metrics, finetuned_rows = evaluate_model(
        "finetuned", args.finetuned_predictions, test_records, scorer
    )

    all_review_rows = base_rows + finetuned_rows
    args.review_csv_out.parent.mkdir(parents=True, exist_ok=True)
    with args.review_csv_out.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=REVIEW_CSV_COLUMNS)
        writer.writeheader()
        writer.writerows(all_review_rows)

    output_payload = {
        "test_file": args.test_file.as_posix(),
        "total_test_examples": len(test_records),
        "max_word_limit": MAX_SUMMARY_WORDS,
        "word_count_method": "Whitespace-tokenized word count via len(text.strip().split())",
        "rouge_config": {
            "library": "rouge-score",
            "metrics": list(ROUGE_TYPES),
            "use_stemmer": True,
        },
        "hallucination_evaluation": {
            "status": "pending_manual_review",
            "manual_review_worksheet": args.review_csv_out.as_posix(),
            "review_rows": len(all_review_rows),
            "note": (
                "Hallucination rate is pending manual human review. "
                "Classify each row in task2_manual_review.csv as Supported, Unsupported, or Unclear."
            ),
        },
        "models": {
            "base": base_metrics,
            "finetuned": finetuned_metrics,
        },
    }

    args.metrics_out.parent.mkdir(parents=True, exist_ok=True)
    args.metrics_out.write_text(json.dumps(output_payload, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(output_payload, indent=2))


if __name__ == "__main__":
    main()
