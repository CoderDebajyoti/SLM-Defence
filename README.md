# SLM-Defence

Domain-adapted `Qwen/Qwen2.5-0.5B-Instruct` LoRA small language model for Indian defence procurement and policy documents (Task 1: context-aware acronym expansion; Task 2: factual summarisation).

## Manual Testing — Task 1: Acronym Expansion

Task 1 performs context-aware expansion of Indian defence procurement and policy acronyms using the fine-tuned `Qwen/Qwen2.5-0.5B-Instruct` + LoRA adapter (`models/qwen2.5-0.5b-defence-lora/`).

Run the interactive manual testing CLI from the repository root in PowerShell:

```powershell
.\.venv\Scripts\python.exe -m demo.manual_test
```

**Example input (Option `1`):**
- **Acronym:** `AoN`
- **Context:** `The Acceptance of Necessity (AoN) is accorded by the competent authority before proceeding with the capital acquisition process.`
- **Finishing multiline input:** After pasting the context passage, type `END` on a new line and press **Enter** to submit.

For full prerequisites, step-by-step instructions, and the observed sample output, see [demo/MANUAL_TESTING_GUIDE.md](demo/MANUAL_TESTING_GUIDE.md).