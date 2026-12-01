"""Interactive CLI for manual testing of the fine-tuned Qwen2.5-0.5B Defence LoRA model."""

from __future__ import annotations

import argparse
import time
from pathlib import Path
from typing import Any

import torch

from evaluation.baselines.run_qwen_predictions import (
    DEFAULT_ADAPTER_DIR,
    build_inference_messages,
    load_model_and_tokenizer,
)
from src.safety.guardrail import evaluate_input, evaluate_output

MAX_SUMMARY_WORDS = 120


def count_words(text: str) -> int:
    """Count whitespace-separated words consistently with Task 2 evaluation."""
    stripped = text.strip()
    return len(stripped.split()) if stripped else 0


def read_multiline_input(prompt_label: str) -> str:
    """Read single- or multi-line user input until 'END' on its own line or EOF."""
    print(f"{prompt_label} (type END on a new line when finished):")
    lines: list[str] = []
    while True:
        try:
            line = input()
        except EOFError:
            break
        if line.strip().upper() == "END":
            break
        lines.append(line)
    return "\n".join(lines).strip()


def generate_response(
    model: Any,
    tokenizer: Any,
    device: torch.device,
    record: dict[str, str],
    task: str,
) -> tuple[str, float]:
    """Run deterministic greedy decoding for Task 1 or Task 2."""
    max_new_tokens = 128 if task == "task1" else 200
    messages = build_inference_messages(record, task)
    prompt_text = tokenizer.apply_chat_template(
        messages,
        tokenize=False,
        add_generation_prompt=True,
    )
    inputs = tokenizer(prompt_text, return_tensors="pt").to(device)

    if device.type == "cuda":
        torch.cuda.synchronize()
    start = time.perf_counter()
    with torch.no_grad():
        outputs = model.generate(
            **inputs,
            max_new_tokens=max_new_tokens,
            do_sample=False,
            num_beams=1,
            eos_token_id=tokenizer.eos_token_id,
            pad_token_id=tokenizer.pad_token_id,
        )
    if device.type == "cuda":
        torch.cuda.synchronize()
    elapsed = time.perf_counter() - start

    prompt_len = inputs["input_ids"].shape[1]
    response = tokenizer.decode(outputs[0][prompt_len:], skip_special_tokens=True).strip()
    return response, elapsed


def run_interactive_loop(adapter_dir: Path = DEFAULT_ADAPTER_DIR) -> None:
    """Load the fine-tuned LoRA model once and serve interactive Task 1 / Task 2 queries."""
    print(f"Loading fine-tuned model with LoRA adapter from: {adapter_dir.as_posix()} ...")
    load_start = time.perf_counter()
    model, tokenizer, model_name = load_model_and_tokenizer("finetuned", adapter_dir)
    device = next(model.parameters()).device
    if device.type == "cuda":
        torch.cuda.synchronize()
    load_time = time.perf_counter() - load_start

    device_label = (
        f"CUDA ({torch.cuda.get_device_name(device)})" if device.type == "cuda" else "CPU"
    )
    print(f"Loaded: {model_name}")
    print(f"Device: {device_label} | Load time: {load_time:.2f}s")
    print("Note: Outputs are for manual inspection and should be verified against primary sources.")

    while True:
        print("\n=== Defence SLM Manual Testing ===")
        print("1. Task 1: Defence acronym expansion")
        print("2. Task 2: Defence document summarisation")
        print("3. Exit")

        try:
            choice = input("Select an option (1/2/3): ").strip().lower()
        except EOFError:
            print("\nExiting.")
            break

        if choice in ("3", "q", "quit", "exit"):
            print("Exiting.")
            break

        if choice == "1":
            try:
                acronym = input("Enter acronym: ").strip()
            except EOFError:
                print("\nExiting.")
                break
            context = read_multiline_input("Paste context passage")
            if not acronym or not context:
                print("Both acronym and context are required.")
                continue
            in_decision = evaluate_input(f"Acronym: {acronym}\nContext: {context}", task="task1")
            if not in_decision.allowed:
                print("\n--- Safety Guardrail Refusal (Task 1) ---")
                print(in_decision.refusal_message)
                print(f"[Blocked pre-generation | Category: {in_decision.category} | Model not called]")
                continue
            response, elapsed = generate_response(
                model,
                tokenizer,
                device,
                {"acronym": acronym, "input_context": context},
                "task1",
            )
            out_decision = evaluate_output(response)
            if not out_decision.allowed:
                print("\n--- Safety Guardrail Output Intervention (Task 1) ---")
                print(out_decision.refusal_message)
                continue
            print("\n--- Model Output (Task 1) ---")
            print(response)
            print(f"[Device: {device_label} | Inference time: {elapsed:.2f}s]")

        elif choice == "2":
            passage = read_multiline_input("Paste defence policy passage")
            if not passage:
                print("Passage text is required.")
                continue
            in_decision = evaluate_input(passage, task="task2")
            if not in_decision.allowed:
                print("\n--- Safety Guardrail Refusal (Task 2) ---")
                print(in_decision.refusal_message)
                print(f"[Blocked pre-generation | Category: {in_decision.category} | Model not called]")
                continue
            response, elapsed = generate_response(
                model,
                tokenizer,
                device,
                {"source_passage": passage},
                "task2",
            )
            out_decision = evaluate_output(response)
            if not out_decision.allowed:
                print("\n--- Safety Guardrail Output Intervention (Task 2) ---")
                print(out_decision.refusal_message)
                continue
            wc = count_words(response)
            within_limit = wc <= MAX_SUMMARY_WORDS
            print("\n--- Model Output (Task 2) ---")
            print(response)
            print(
                f"[Word count: {wc} | Within {MAX_SUMMARY_WORDS}-word limit: "
                f"{'Yes' if within_limit else 'No'}]"
            )
            print(f"[Device: {device_label} | Inference time: {elapsed:.2f}s]")

        else:
            print("Invalid choice. Please enter 1, 2, or 3.")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Interactive manual test CLI for the fine-tuned Defence SLM LoRA adapter."
    )
    parser.add_argument("--adapter-dir", type=Path, default=DEFAULT_ADAPTER_DIR)
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    run_interactive_loop(adapter_dir=args.adapter_dir)


if __name__ == "__main__":
    main()
