"""Unified SFT instruction formatter, token-length measurement, and loss-masking utilities."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

TASK1_INSTRUCTION = (
    "[TASK: ACRONYM_EXPANSION] Given the Indian defence context below, provide the exact "
    "official expansion and a concise one-line meaning for the specified acronym. Do not invent facts."
)
TASK2_INSTRUCTION = (
    "[TASK: SUMMARISATION] Summarise the following public Indian defence document passage "
    "in at most 120 words, using only facts explicitly stated in the passage."
)
SYSTEM_PROMPT = (
    "You are an Indian defence policy and procurement assistant. "
    "Follow the task instruction strictly and rely only on the provided text "
    "without introducing unsupported information."
)

IGNORE_INDEX = -100
DEFAULT_MAX_LENGTH = 3072


def to_unified_record(record: dict[str, Any], task_type: str) -> dict[str, Any]:
    """Convert a cleaned Task 1 or Task 2 record into the unified SFT schema."""
    if task_type == "acronym_expansion":
        return {
            "id": record["id"],
            "task_type": "acronym_expansion",
            "instruction": TASK1_INSTRUCTION,
            "input": f"Acronym: {record['acronym']}\nContext: {record['input_context']}",
            "output": f"Expansion: {record['expected_expansion']}\nMeaning: {record['expected_meaning']}",
            "source_document": record["source_document"],
            "source_page_start": record["source_page"],
            "source_page_end": record["source_page"],
            "verification_status": record["verification_status"],
        }
    if task_type == "summarisation":
        return {
            "id": record["id"],
            "task_type": "summarisation",
            "instruction": TASK2_INSTRUCTION,
            "input": record["source_passage"],
            "output": record["reference_summary"],
            "source_document": record["source_document"],
            "source_page_start": record["source_page_start"],
            "source_page_end": record["source_page_end"],
            "verification_status": record["verification_status"],
        }
    raise ValueError(f"Unsupported task_type: {task_type}")


def to_chat_messages(unified_record: dict[str, Any]) -> list[dict[str, str]]:
    """Convert a unified SFT record into standard chat-template messages."""
    return [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": f"{unified_record['instruction']}\n\n{unified_record['input']}"},
        {"role": "assistant", "content": unified_record["output"]},
    ]


def configure_padding_token(tokenizer: Any) -> dict[str, Any]:
    """Ensure pad_token is valid and distinct from eos_token where supported."""
    eos_token = getattr(tokenizer, "eos_token", None)
    eos_token_id = getattr(tokenizer, "eos_token_id", None)
    pad_token = getattr(tokenizer, "pad_token", None)
    pad_token_id = getattr(tokenizer, "pad_token_id", None)

    if pad_token is None or pad_token_id is None or pad_token_id == eos_token_id:
        vocab = tokenizer.get_vocab() if hasattr(tokenizer, "get_vocab") else {}
        if "<|endoftext|>" in vocab and vocab["<|endoftext|>"] != eos_token_id:
            tokenizer.pad_token = "<|endoftext|>"
            if hasattr(tokenizer, "pad_token_id"):
                tokenizer.pad_token_id = vocab["<|endoftext|>"]
            pad_token = tokenizer.pad_token
            pad_token_id = vocab["<|endoftext|>"]
        elif getattr(tokenizer, "unk_token", None) and tokenizer.unk_token_id != eos_token_id:
            tokenizer.pad_token = tokenizer.unk_token
            pad_token = tokenizer.pad_token
            pad_token_id = tokenizer.pad_token_id

    return {
        "eos_token": eos_token,
        "eos_token_id": eos_token_id,
        "pad_token": pad_token,
        "pad_token_id": pad_token_id,
        "pad_distinct_from_eos": pad_token_id is not None and pad_token_id != eos_token_id,
    }


def tokenize_with_assistant_loss_mask(
    unified_record: dict[str, Any],
    tokenizer: Any,
    max_length: int = DEFAULT_MAX_LENGTH,
) -> dict[str, list[int]]:
    """Tokenize a unified record without silent truncation and mask non-assistant tokens.

    Raises ValueError if the complete sequence exceeds max_length, if prompt token
    boundaries do not align with the full chat sequence, or if zero assistant tokens
    remain unmasked.
    """
    messages = to_chat_messages(unified_record)
    prompt_messages = messages[:-1]

    prompt_text = tokenizer.apply_chat_template(
        prompt_messages,
        tokenize=False,
        add_generation_prompt=True,
    )
    full_text = tokenizer.apply_chat_template(
        messages,
        tokenize=False,
        add_generation_prompt=False,
    )

    prompt_ids: list[int] = list(
        tokenizer(prompt_text, add_special_tokens=False, truncation=False)["input_ids"]
    )
    full_enc = tokenizer(
        full_text,
        add_special_tokens=False,
        truncation=False,
    )
    input_ids: list[int] = list(full_enc["input_ids"])
    attention_mask: list[int] = list(full_enc["attention_mask"])

    if len(input_ids) > max_length:
        raise ValueError(
            f"Record {unified_record['id']} exceeds max_length={max_length} "
            f"({len(input_ids)} tokens); refusing silent truncation."
        )

    mask_len = len(prompt_ids)
    if len(input_ids) <= mask_len or input_ids[:mask_len] != prompt_ids:
        raise ValueError(
            f"Prompt token boundary mismatch for {unified_record['id']}; "
            "cannot safely apply assistant-only loss masking."
        )

    labels = [IGNORE_INDEX] * mask_len + input_ids[mask_len:]
    unmasked_count = sum(1 for lbl in labels if lbl != IGNORE_INDEX)
    if unmasked_count <= 0:
        raise AssertionError(
            f"Record {unified_record['id']} produced zero unmasked assistant tokens."
        )

    return {
        "input_ids": input_ids,
        "attention_mask": attention_mask,
        "labels": labels,
    }


def measure_token_lengths(
    records: list[dict[str, Any]],
    tokenizer: Any,
    max_length: int = DEFAULT_MAX_LENGTH,
) -> dict[str, Any]:
    """Measure exact prompt, assistant, and full conversation token lengths."""
    max_prompt_tokens = 0
    max_assistant_tokens = 0
    max_total_tokens = 0
    exceeding_ids: list[str] = []

    for rec in records:
        messages = to_chat_messages(rec)
        prompt_text = tokenizer.apply_chat_template(
            messages[:-1],
            tokenize=False,
            add_generation_prompt=True,
        )
        full_text = tokenizer.apply_chat_template(
            messages,
            tokenize=False,
            add_generation_prompt=False,
        )
        prompt_len = len(tokenizer(prompt_text, add_special_tokens=False, truncation=False)["input_ids"])
        full_len = len(tokenizer(full_text, add_special_tokens=False, truncation=False)["input_ids"])
        assistant_len = full_len - prompt_len

        max_prompt_tokens = max(max_prompt_tokens, prompt_len)
        max_assistant_tokens = max(max_assistant_tokens, assistant_len)
        max_total_tokens = max(max_total_tokens, full_len)
        if full_len > max_length:
            exceeding_ids.append(rec["id"])

    return {
        "record_count": len(records),
        "max_prompt_tokens": max_prompt_tokens,
        "max_assistant_tokens": max_assistant_tokens,
        "max_total_tokens": max_total_tokens,
        "max_length_limit": max_length,
        "exceeding_max_length_ids": exceeding_ids,
    }


def validate_splits_with_tokenizer(
    tokenizer: Any,
    train_path: Path = Path("data/processed/sft_train_unified.jsonl"),
    dev_path: Path = Path("data/processed/sft_dev_unified.jsonl"),
    max_length: int = DEFAULT_MAX_LENGTH,
) -> dict[str, Any]:
    """Validate all train and dev unified records against a Hugging Face tokenizer."""
    def _load(path: Path) -> list[dict[str, Any]]:
        with path.open(encoding="utf-8") as f:
            return [json.loads(ln) for ln in f]

    train_records = _load(train_path)
    dev_records = _load(dev_path)

    tok_info = configure_padding_token(tokenizer)
    train_lengths = measure_token_lengths(train_records, tokenizer, max_length=max_length)
    dev_lengths = measure_token_lengths(dev_records, tokenizer, max_length=max_length)

    eos_id = tok_info["eos_token_id"]
    for split_name, records in (("train", train_records), ("dev", dev_records)):
        for rec in records:
            enc = tokenize_with_assistant_loss_mask(rec, tokenizer, max_length=max_length)
            labels = enc["labels"]
            unmasked = [lbl for lbl in labels if lbl != IGNORE_INDEX]
            assert unmasked, f"{split_name}:{rec['id']} has all -100 labels"
            if eos_id is not None:
                assert eos_id in unmasked, f"{split_name}:{rec['id']} missing eos_token_id in assistant labels"

    return {
        "tokenizer": tok_info,
        "train": train_lengths,
        "dev": dev_lengths,
        "status": "PASSED",
    }


def build_unified_splits(
    t1_train_path: Path = Path("data/processed/task1_train_clean.jsonl"),
    t1_dev_path: Path = Path("data/processed/task1_dev_clean.jsonl"),
    t2_train_path: Path = Path("data/processed/task2_train_clean.jsonl"),
    t2_dev_path: Path = Path("data/processed/task2_dev_clean.jsonl"),
    out_train_path: Path = Path("data/processed/sft_train_unified.jsonl"),
    out_dev_path: Path = Path("data/processed/sft_dev_unified.jsonl"),
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """Build separate unified SFT train and dev JSONL files."""
    def _load(path: Path) -> list[dict[str, Any]]:
        with path.open(encoding="utf-8") as f:
            return [json.loads(ln) for ln in f]

    t1_train = _load(t1_train_path)
    t2_train = _load(t2_train_path)
    t1_dev = _load(t1_dev_path)
    t2_dev = _load(t2_dev_path)

    train_unified = [to_unified_record(r, "acronym_expansion") for r in t1_train] + [
        to_unified_record(r, "summarisation") for r in t2_train
    ]
    dev_unified = [to_unified_record(r, "acronym_expansion") for r in t1_dev] + [
        to_unified_record(r, "summarisation") for r in t2_dev
    ]

    for path, rows in ((out_train_path, train_unified), (out_dev_path, dev_unified)):
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("w", encoding="utf-8") as f:
            for r in rows:
                f.write(json.dumps(r, ensure_ascii=False) + "\n")

    return train_unified, dev_unified


def main() -> None:
    parser = argparse.ArgumentParser(description="Unified SFT formatter and tokenizer validator.")
    parser.add_argument("--build", action="store_true", help="Rebuild unified SFT train/dev JSONL files.")
    parser.add_argument("--validate-tokenizer", type=str, default=None, help="HF model/tokenizer ID to validate.")
    parser.add_argument("--max-length", type=int, default=DEFAULT_MAX_LENGTH)
    args = parser.parse_args()

    if args.build:
        build_unified_splits()
    if args.validate_tokenizer:
        from transformers import AutoTokenizer

        tok = AutoTokenizer.from_pretrained(args.validate_tokenizer)
        report = validate_splits_with_tokenizer(tok, max_length=args.max_length)
        print(json.dumps(report, indent=2))
    if not args.build and not args.validate_tokenizer:
        build_unified_splits()


if __name__ == "__main__":
    main()
