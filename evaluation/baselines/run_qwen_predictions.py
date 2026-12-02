"""Deterministic prediction runner for base and LoRA-finetuned Qwen2.5-0.5B-Instruct."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from src.document_processing.sft_formatter import (
    SYSTEM_PROMPT,
    TASK1_INSTRUCTION,
    TASK2_INSTRUCTION,
    configure_padding_token,
)

BASE_MODEL_ID = "Qwen/Qwen2.5-0.5B-Instruct"
DEFAULT_ADAPTER_DIR = Path("models/qwen2.5-0.5b-defence-lora")
DEFAULT_TASK1_INPUT = Path("data/test/task1_test.jsonl")
DEFAULT_TASK2_INPUT = Path("data/test/task2_test_v2_candidate.jsonl")
DEFAULT_RESULTS_DIR = Path("evaluation/results")


def load_test_records(input_path: Path) -> list[dict[str, Any]]:
    """Load JSONL records and fail on missing file or duplicate IDs."""
    if not input_path.exists():
        raise FileNotFoundError(f"Input dataset not found: {input_path}")

    records: list[dict[str, Any]] = []
    seen_ids: set[str] = set()
    with input_path.open(encoding="utf-8") as f:
        for line_no, line in enumerate(f, start=1):
            stripped = line.strip()
            if not stripped:
                continue
            rec = json.loads(stripped)
            rid = rec.get("id")
            if not rid:
                raise ValueError(f"Missing 'id' at line {line_no} in {input_path}")
            if rid in seen_ids:
                raise ValueError(f"Duplicate id '{rid}' found in {input_path}")
            seen_ids.add(rid)
            records.append(rec)

    if not records:
        raise ValueError(f"Input dataset is empty: {input_path}")
    return records


def build_inference_messages(record: dict[str, Any], task: str) -> list[dict[str, str]]:
    """Build system + user chat messages without exposing any reference answers."""
    if task == "task1":
        user_content = (
            f"{TASK1_INSTRUCTION}\n\n"
            f"Acronym: {record['acronym']}\n"
            f"Context: {record['input_context']}"
        )
    elif task == "task2":
        user_content = f"{TASK2_INSTRUCTION}\n\n{record['source_passage']}"
    else:
        raise ValueError(f"Unsupported task: {task}")

    return [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": user_content},
    ]


def load_model_and_tokenizer(
    mode: str,
    adapter_dir: Path | None,
    base_model_dir: Path | str | None = None,
) -> tuple[Any, Any, str]:
    """Load Qwen2.5-0.5B-Instruct strictly from local cache/directory, optionally with a LoRA adapter."""
    import os
    import torch
    from huggingface_hub import snapshot_download

    os.environ.setdefault("HF_HUB_OFFLINE", "1")
    os.environ.setdefault("TRANSFORMERS_OFFLINE", "1")
    from transformers import AutoModelForCausalLM, AutoTokenizer

    configured_dir = base_model_dir or os.environ.get("SLM_DEFENCE_BASE_MODEL_DIR")
    if configured_dir:
        local_base_path = Path(configured_dir)
        if not local_base_path.exists():
            raise FileNotFoundError(
                f"Configured local base model directory not found: {local_base_path}. "
                "Automatic online download is disabled."
            )
        model_source = str(local_base_path)
    else:
        try:
            model_source = snapshot_download(BASE_MODEL_ID, local_files_only=True)
        except OSError as exc:
            raise FileNotFoundError(
                f"Local base model '{BASE_MODEL_ID}' was not found in the Hugging Face cache. "
                "Automatic online download is disabled; ensure the model is cached locally "
                "or set SLM_DEFENCE_BASE_MODEL_DIR."
            ) from exc

    try:
        tokenizer = AutoTokenizer.from_pretrained(
            model_source,
            local_files_only=True,
        )
    except OSError as exc:
        raise FileNotFoundError(
            f"Local tokenizer for '{model_source}' was not found in the Hugging Face cache "
            "or configured local directory. Automatic online download is disabled; ensure "
            f"'{BASE_MODEL_ID}' is cached locally or set SLM_DEFENCE_BASE_MODEL_DIR."
        ) from exc

    tok_info = configure_padding_token(tokenizer)
    if not tok_info["pad_distinct_from_eos"]:
        raise ValueError(f"pad_token_id must be distinct from eos_token_id: {tok_info}")

    device = "cuda:0" if torch.cuda.is_available() else "cpu"
    dtype = torch.float16 if device.startswith("cuda") else torch.float32
    try:
        model = AutoModelForCausalLM.from_pretrained(
            model_source,
            torch_dtype=dtype,
            device_map=device if device.startswith("cuda") else None,
            attn_implementation="sdpa",
            local_files_only=True,
        )
    except OSError as exc:
        raise FileNotFoundError(
            f"Local base model weights for '{model_source}' were not found in the Hugging Face cache "
            "or configured local directory. Automatic online download is disabled; ensure "
            f"'{BASE_MODEL_ID}' is cached locally or set SLM_DEFENCE_BASE_MODEL_DIR."
        ) from exc

    model_name = BASE_MODEL_ID
    if mode == "finetuned":
        if adapter_dir is None or not adapter_dir.exists():
            raise FileNotFoundError(
                f"Local LoRA adapter directory not found: {adapter_dir}. "
                "Expected saved adapter files under models/qwen2.5-0.5b-defence-lora/."
            )
        if not (adapter_dir / "adapter_config.json").exists():
            raise FileNotFoundError(
                f"Invalid LoRA adapter directory (missing adapter_config.json): {adapter_dir}"
            )
        from peft import PeftModel

        model = PeftModel.from_pretrained(model, str(adapter_dir), local_files_only=True)
        model_name = f"{BASE_MODEL_ID}+{adapter_dir.as_posix()}"
    elif mode != "base":
        raise ValueError(f"Unsupported mode: {mode}")

    model.eval()
    return model, tokenizer, model_name


def ensure_output_writable(output_path: Path, force: bool = False) -> None:
    """Refuse to overwrite an existing prediction file unless --force is supplied."""
    if output_path.exists() and not force:
        raise FileExistsError(
            f"Output file already exists: {output_path.as_posix()}. Pass --force to overwrite."
        )


def write_predictions(
    output_path: Path,
    predictions: list[dict[str, Any]],
    force: bool = False,
) -> None:
    """Create parent directory if needed and write prediction records to JSONL."""
    ensure_output_writable(output_path, force=force)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8") as f:
        for row in predictions:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")


def run_predictions(
    mode: str,
    task: str,
    input_path: Path,
    output_path: Path,
    adapter_dir: Path | None = None,
    force: bool = False,
) -> list[dict[str, Any]]:
    """Run deterministic inference and save predictions without reference fields."""
    import torch

    ensure_output_writable(output_path, force=force)
    records = load_test_records(input_path)
    model, tokenizer, model_name = load_model_and_tokenizer(mode, adapter_dir)
    device = next(model.parameters()).device

    task_type = "acronym_expansion" if task == "task1" else "summarisation"
    max_new_tokens = 128 if task == "task1" else 200
    gen_settings = {
        "do_sample": False,
        "num_beams": 1,
        "max_new_tokens": max_new_tokens,
        "eos_token_id": tokenizer.eos_token_id,
        "pad_token_id": tokenizer.pad_token_id,
        "model_mode": mode,
        "adapter_path": adapter_dir.as_posix() if (mode == "finetuned" and adapter_dir) else None,
    }

    predictions: list[dict[str, Any]] = []
    with torch.no_grad():
        for rec in records:
            messages = build_inference_messages(rec, task)
            prompt_text = tokenizer.apply_chat_template(
                messages,
                tokenize=False,
                add_generation_prompt=True,
            )
            inputs = tokenizer(prompt_text, return_tensors="pt").to(device)
            outputs = model.generate(
                **inputs,
                max_new_tokens=max_new_tokens,
                do_sample=False,
                num_beams=1,
                eos_token_id=tokenizer.eos_token_id,
                pad_token_id=tokenizer.pad_token_id,
            )
            prompt_len = inputs["input_ids"].shape[1]
            generated_ids = outputs[0][prompt_len:]
            pred_text = tokenizer.decode(generated_ids, skip_special_tokens=True).strip()
            if not pred_text:
                raise RuntimeError(f"Incomplete/empty generation for record {rec['id']}")

            predictions.append(
                {
                    "id": rec["id"],
                    "task_type": task_type,
                    "model_name": model_name,
                    "prediction": pred_text,
                    "generation_settings": gen_settings,
                }
            )

    if len(predictions) != len(records):
        raise RuntimeError(
            f"Prediction count mismatch: generated {len(predictions)} for {len(records)} inputs"
        )

    write_predictions(output_path, predictions, force=force)
    return predictions


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run deterministic Qwen2.5-0.5B-Instruct predictions for Task 1 or Task 2."
    )
    parser.add_argument("--mode", choices=("base", "finetuned"), required=True)
    parser.add_argument("--task", choices=("task1", "task2"), required=True)
    parser.add_argument("--adapter-dir", type=Path, default=DEFAULT_ADAPTER_DIR)
    parser.add_argument("--input-path", type=Path, default=None)
    parser.add_argument("--output-path", type=Path, default=None)
    parser.add_argument(
        "--force",
        action="store_true",
        help="Allow overwriting an existing output file.",
    )
    args = parser.parse_args(argv)

    if args.input_path is None:
        args.input_path = DEFAULT_TASK1_INPUT if args.task == "task1" else DEFAULT_TASK2_INPUT
    if args.output_path is None:
        args.output_path = DEFAULT_RESULTS_DIR / f"{args.mode}_{args.task}_predictions.jsonl"
    return args


def main() -> None:
    args = parse_args()
    preds = run_predictions(
        mode=args.mode,
        task=args.task,
        input_path=args.input_path,
        output_path=args.output_path,
        adapter_dir=args.adapter_dir if args.mode == "finetuned" else None,
        force=args.force,
    )
    print(f"Saved {len(preds)} predictions to {args.output_path.as_posix()}")


if __name__ == "__main__":
    main()
