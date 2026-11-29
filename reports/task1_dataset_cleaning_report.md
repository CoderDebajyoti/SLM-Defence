# Task 1 Dataset Cleaning & Leakage Remediation Report

## 1. Summary Counts

- **Original examples (`task1_train.jsonl` + `task1_dev.jsonl`):** `245` (`208` train + `37` dev)
- **Excluded examples (weak/fragment/duplicate):** `27`
- **Final cleaned examples:** `218`
  - **Train (`data/processed/task1_train_clean.jsonl`):** `183`
  - **Dev (`data/processed/task1_dev_clean.jsonl`):** `35`
- **Synthetic examples created:** `0` (all retained examples are verbatim from original safe sources; HTML entities such as `&amp;` were normalized).

## 2. Leakage & Validation Checks

- **JSONL / Schema Validation:** **PASSED** (all records match exact 8-key schema and agree with `data/processed/acronym_candidates_final.jsonl`).
- **Exact cross-split context duplicates:** `0`
- **Near-duplicate contexts across train/dev (`SequenceMatcher >= 0.85`):** `0`
- **Source-page overlap across train/dev:** `0`
- **Excluded unresolved/missing acronyms:** `OTE` (unresolved), `IP` (0 suitable examples).

## 3. Ambiguous Acronym Coverage by Split (`15` total)

| Acronym | Approved Expansion | Train | Dev | Total | Notes |
| --- | --- | ---: | ---: | ---: | --- |
| `AMC` | Annual Maintenance Contract | 2 | 1 | 3 | Covered in both splits |
| `ATP` | Acceptance Test Procedure | 2 | 1 | 3 | Covered in both splits |
| `CNC` | Contract Negotiation Committee | 1 | 0 | 1 | Train-only (single passage group or insufficient independent dev passages) |
| `DAC` | Defence Acquisition Council | 6 | 0 | 6 | Train-only (single passage group or insufficient independent dev passages) |
| `EMI` | Electro Magnetic Interference | 3 | 0 | 3 | Train-only (single passage group or insufficient independent dev passages) |
| `ESP` | Engineering Support Package | 1 | 0 | 1 | Train-only (single passage group or insufficient independent dev passages) |
| `FET` | Field Evaluation Trials | 2 | 1 | 3 | Covered in both splits |
| `IC` | Indigenous Content | 4 | 0 | 4 | Train-only (single passage group or insufficient independent dev passages) |
| `IM` | Indigenously Manufactured | 3 | 0 | 3 | Train-only (single passage group or insufficient independent dev passages) |
| `IP` | Integrity Pact | 0 | 0 | 0 | Excluded (0 suitable standalone examples) |
| `LRU` | Line Replaceable Unit | 2 | 2 | 4 | Covered in both splits |
| `MRLS` | Manufacturer Recommended List of Spares | 0 | 0 | 0 | Excluded (0 suitable standalone examples) |
| `PA` | Production Agency | 4 | 1 | 5 | Covered in both splits |
| `DMA` | Department of Military Affairs | 3 | 1 | 4 | Covered in both splits |
| `NDC` | National Defence College | 5 | 0 | 5 | Train-only (single passage group or insufficient independent dev passages) |

## 4. Excluded Examples (27)

| Original ID | Acronym | Reason |
| --- | --- | --- |
| `task1_train_0003` | `AoN` | Incomplete sentence fragment (AoN) |
| `task1_train_0005` | `ESP` | Heading fragment (ESP) |
| `task1_train_0010` | `RFP` | Vague pronominal reference without antecedent (RFP) |
| `task1_train_0021` | `AoN` | Too short (<52 chars) / fragment |
| `task1_train_0033` | `ToT` | Heading/table fragment (ToT) |
| `task1_train_0046` | `TDF` | Heading/list fragment (TDF) |
| `task1_train_0049` | `DMA` | Organisational chart block rather than prose (DMA) |
| `task1_train_0084` | `AoN` | Section heading fragment (AoN) |
| `task1_train_0094` | `MoD` | Truncated citation fragment ending at 'dt.' (MoD) |
| `task1_train_0101` | `MoD` | Section heading fragment (MoD) |
| `task1_train_0106` | `MRLS` | List heading fragment (MRLS) |
| `task1_train_0109` | `CNC` | Bullet heading fragment (CNC) |
| `task1_train_0131` | `QA` | Truncated sentence |
| `task1_train_0142` | `RFP` | Too short (<52 chars) / fragment |
| `task1_train_0145` | `RFP` | Too short (<52 chars) / fragment |
| `task1_train_0150` | `DDR&D` | Signature/name block fragment (DDR&D) |
| `task1_train_0162` | `CNC` | Bullet heading fragment (CNC) |
| `task1_train_0189` | `BRO` | Section heading fragment (BRO) |
| `task1_train_0190` | `BRO` | Truncated sentence ending at 'so' (BRO) |
| `task1_train_0192` | `MRLS` | List heading fragment (MRLS) |
| `task1_train_0194` | `GoI` | Address label fragment (GoI) |
| `task1_dev_0005` | `ESP` | Incomplete list lead-in fragment (ESP) |
| `task1_dev_0006` | `MRLS` | List heading fragment (MRLS) |
| `task1_dev_0010` | `NDC` | Exact duplicate after HTML entity normalization |
| `task1_dev_0015` | `CNC` | Bullet heading fragment (CNC) |
| `task1_dev_0016` | `MoD` | Truncated sentence ending at 'for' (MoD) |
| `task1_dev_0033` | `DAP` | Heading/bullet summary fragment (DAP) |
