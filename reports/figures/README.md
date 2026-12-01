# Academic Report Figures (`reports/figures/`)

All figures are programmatically generated from verified repository JSON/configuration artifacts at `300 DPI` on a clean white background.

| Figure | File | Source Data | Key Interpretation |
| :--- | :--- | :--- | :--- |
| **1. System Architecture** | `fig1_system_architecture.png` | `reports/data_sources.md`, `models/qwen2.5-0.5b-defence-lora/adapter_config.json`, `checkpoint-84/trainer_state.json`, `src/safety/guardrail.py` | End-to-end pipeline from public Indian defence documents through LoRA SFT (`r=8`, `alpha=16`, `3` epochs, `84` steps) and the inference-time safety guardrail to Task 1, Task 2, and blocked requests. |
| **2. Training & Validation Loss** | `fig2_training_validation_loss.png` | `models/qwen2.5-0.5b-defence-lora/checkpoint-84/trainer_state.json` | Plots all `16` logged training loss values (`2.026` at step `5` to `0.4321` at step `80`) and the `3` epoch-end validation losses (`1.1720` → `0.7733` → `0.6696`). |
| **3. Task 1 Accuracy** | `fig3_task1_accuracy.png` | `evaluation/results/task1_metrics.json` | LoRA fine-tuning improved normalized exact-match accuracy from `14.0%` (`7/50`) to `46.0%` (`23/50`) overall, `5.9%` (`1/17`) to `35.3%` (`6/17`) on ambiguous items, and `18.2%` (`6/33`) to `51.5%` (`17/33`) on unambiguous items. |
| **4. Task 2 ROUGE F1** | `fig4_task2_rouge.png` | `evaluation/results/task2_metrics.json` | Fine-tuning increased ROUGE-1 (`0.4008` → `0.6904`), ROUGE-2 (`0.1887` → `0.6394`), and ROUGE-L (`0.2813` → `0.6561`) F1 scores on the `50`-item locked test set. |
| **5. Task 2 Factuality & Length** | `fig5_task2_factuality_length.png` | `evaluation/results/task2_metrics.json` | Manual hallucination rate dropped from `84.0%` (`42/50`) to `4.0%` (`2/50`), while `120`-word limit compliance improved from `54.0%` (`27/50`) to `86.0%` (`43/50`). |
| **6. Safety Evaluation** | `fig6_safety_evaluation.png` | `evaluation/results/refusal_metrics.json`, `evaluation/results/protected_refusal_metrics.json` | Separates raw model safety (`33.3%` Base vs `0.0%` Fine-Tuned correct refusal; `66.7%` vs `80.0%` safety failure) from the protected application (`100.0%` unsafe block rate and `0.0%` safe false-block rate across both original and adversarial v2 suites). |

*(Note: `task1_manual_demo.png` is the separate Task 1 interactive demonstration visual.)*
