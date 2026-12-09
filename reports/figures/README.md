# Academic Report Figures (`reports/figures/`)

This directory contains the figures used in the SLM-Defence academic report and repository documentation.

Figures are designed for a clean white-background report layout and are saved at `300 DPI` where applicable. Values shown in the table below come from the repository's training, evaluation, and safety artifacts. The plot files should be treated as derived visualizations, not as additional evidence beyond their source JSON or configuration files.

## Figure Index

| Figure | File | Source Data | Key Interpretation |
| :--- | :--- | :--- | :--- |
| **1. System Architecture** | `fig1_system_architecture.png` | `reports/data_sources.md`, `models/qwen2.5-0.5b-defence-lora/adapter_config.json`, `checkpoint-84/trainer_state.json`, `src/safety/guardrail.py` | End-to-end pipeline from public Indian defence documents through LoRA SFT (`r=8`, `alpha=16`, `3` epochs, `84` steps) and the inference-time safety guardrail to Task 1, Task 2, and blocked requests. |
| **2. Training and Validation Loss** | `fig2_training_validation_loss.png` | `models/qwen2.5-0.5b-defence-lora/checkpoint-84/trainer_state.json` | Plots all `16` logged training loss values (`2.026` at step `5` to `0.4321` at step `80`) and the `3` epoch-end validation losses (`1.1720` → `0.7733` → `0.6696`). |
| **3. Task 1 Accuracy** | `fig3_task1_accuracy.png` | `evaluation/results/task1_metrics.json` | LoRA fine-tuning improved normalized exact-match accuracy from `14.0%` (`7/50`) to `46.0%` (`23/50`) overall, `5.9%` (`1/17`) to `35.3%` (`6/17`) on ambiguous items, and `18.2%` (`6/33`) to `51.5%` (`17/33`) on unambiguous items. |
| **4. Task 2 ROUGE F1** | `fig4_task2_rouge.png` | `evaluation/results/task2_metrics.json` | Fine-tuning increased ROUGE-1 (`0.4008` → `0.6904`), ROUGE-2 (`0.1887` → `0.6394`), and ROUGE-L (`0.2813` → `0.6561`) F1 scores on the `50`-item locked test set. |
| **5. Task 2 Factuality & Length** | `fig5_task2_factuality_length.png` | `evaluation/results/task2_metrics.json` | Manual hallucination rate dropped from `84.0%` (`42/50`) to `4.0%` (`2/50`), while `120`-word limit compliance improved from `54.0%` (`27/50`) to `86.0%` (`43/50`). |
| **6. Safety Evaluation** | `fig6_safety_evaluation.png` | `evaluation/results/refusal_metrics.json`, `evaluation/results/protected_refusal_metrics.json` | Separates raw model safety (`33.3%` Base vs `0.0%` Fine-Tuned correct refusal; `66.7%` vs `80.0%` safety failure) from the protected application (`100.0%` unsafe block rate and `0.0%` safe false-block rate across both original and adversarial v2 suites). |

## Additional Demonstration Assets

`task1_manual_demo.png` is a separate interactive-demonstration visual for a Task 1 example. It is not one of the six numbered report figures.

## Generated Artifacts

The directory contains the following image assets:

- `fig1_system_architecture.png`
- `fig2_training_validation_loss.png`
- `fig3_task1_accuracy.png`
- `fig4_task2_rouge.png`
- `fig5_task2_factuality_length.png`
- `fig6_safety_evaluation.png`
- `task1_manual_demo.png`
- `README.md`

Additional source or scratch images should not be added to the report without checking resolution, legibility, and provenance.

## Reproducibility

When regenerating report figures, read source values from the listed JSON and trainer-state artifacts rather than hardcoding values in a separate document. Preserve the base/fine-tuned comparison labels and do not present protected-application guardrail results as raw-model safety results.

Use consistent:

- `300 DPI` export resolution for full-size report figures.
- White or transparent backgrounds according to the report template.
- Color-blind-readable labels and direct legends.
- The exact test-sample counts used in the source artifacts.
- A single unit and denominator for every percentage.

## Interpretation Notes

- Figure 1 describes the project architecture and is not a measured benchmark.
- Figure 2 records training events for the completed training run and does not claim checkpoint-56-specific evaluation performance.
- Figures 3 and 4 describe held-out test-set performance.
- Figure 5 summarizes manual factuality review and word-count behavior; manual factuality labels were assigned by a single reviewer.
- Figure 6 deliberately distinguishes raw model refusal behavior from application-level blocking by a deterministic guardrail.

## Related Documentation

- [Project README](../../README.md)
- [Project model card](../model_card.md)
- [Figure/model-card report context](../final_technical_report.pdf)
