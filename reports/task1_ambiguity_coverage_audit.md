# Task 1 Ambiguity, Coverage & Quality Audit Report

- **Audited files (unmodified):**
  - `data/processed/acronym_candidates_final.jsonl` (`59` reference entries; `15` marked `ambiguity_flag: true`)
  - `data/processed/task1_train.jsonl` (`208` examples)
  - `data/processed/task1_dev.jsonl` (`37` examples)
  - `reports/task1_dataset_report.md`

---

## 1. Agreement with Approved Reference Dataset (Check 6)

- **Expansion & meaning consistency:** `0` mismatches across all `245` examples (`208` train + `37` dev). Every `expected_expansion` and `expected_meaning` matches `data/processed/acronym_candidates_final.jsonl` exactly.

---

## 2. Ambiguous Acronyms: Train/Dev Coverage & Missing-Dev Gaps (Checks 1, 2, 7)

All `15` acronyms marked `ambiguity_flag: true` in `data/processed/acronym_candidates_final.jsonl`:

| # | Acronym | Approved Expansion | Train | Dev | Total | Coverage Status |
| ---: | --- | --- | ---: | ---: | ---: | --- |
| 1 | `AMC` | Annual Maintenance Contract | 3 | 0 | 3 | **Train-only (0 in dev)** |
| 2 | `ATP` | Acceptance Test Procedure | 3 | 0 | 3 | **Train-only (0 in dev)** |
| 3 | `CNC` | Contract Negotiation Committee | 3 | 1 | 4 | Covered in both |
| 4 | `DAC` | Defence Acquisition Council | 5 | 1 | 6 | Covered in both |
| 5 | `EMI` | Electro Magnetic Interference | 2 | 1 | 3 | Covered in both |
| 6 | `ESP` | Engineering Support Package | 2 | 1 | 3 | Covered in both |
| 7 | `FET` | Field Evaluation Trials | 3 | 0 | 3 | **Train-only (0 in dev)** |
| 8 | `IC` | Indigenous Content | 3 | 1 | 4 | Covered in both |
| 9 | `IM` | Indigenously Manufactured | 2 | 1 | 3 | Covered in both |
| 10 | `IP` | Integrity Pact | 0 | 0 | 0 | **0 in both splits** |
| 11 | `LRU` | Line Replaceable Unit | 4 | 0 | 4 | **Train-only (0 in dev)** |
| 12 | `MRLS` | Manufacturer Recommended List of Spares | 2 | 1 | 3 | Covered in both |
| 13 | `PA` | Production Agency | 5 | 0 | 5 | **Train-only (0 in dev)** |
| 14 | `DMA` | Department of Military Affairs | 4 | 1 | 5 | Covered in both |
| 15 | `NDC` | National Defence College | 5 | 1 | 6 | Covered in both |

- **Gap summary (Check 7):**
  - `5` ambiguous acronyms have examples in `train` but **none in `dev`**: `AMC`, `ATP`, `FET`, `LRU`, `PA`.
  - `1` ambiguous acronym (`IP`) has **`0` examples in both** `train` and `dev`.

---

## 3. Context Support & Quality Issues (Checks 3 & 4)

### 3.1 Ambiguous Acronym Contexts Needing Review

While none of the `245` examples pull in a wrong civilian meaning (e.g., `AMC` never uses `Army Medical Corps`), the following specific ambiguous-acronym examples have weak, fragmented, or noisy contexts:

- **`task1_train_0005` (`ESP`, len=91):** Section heading fragment (`"Annexure I to Appendix C ESP, MRLS AND TRAINING Instructions to the Acquisition Planners 1."`) rather than a full explanatory sentence.
- **`task1_train_0106`, `task1_train_0192`, `task1_dev_0006` (`MRLS`, len=51–59):** Short list/heading fragments (`"Manufacturer’s Recommended List of Spares (MRLS) 5."`) rather than full contextual prose.
- **`task1_train_0109`, `task1_train_0162`, `task1_dev_0015` (`CNC`, len=64–68):** Short bullet headings (`"Commercial Negotiations by Contract Negotiation Committee (CNC)."`).
- **`task1_train_0049` (`DMA`, len=365):** Extracted from an organisational chart block (`"ORGANIZATIONAL cHART DEPARTMENT Of MILITARy AffAIRS..."`) rather than prose.
- **`task1_train_0080` (`NDC`, len=187):** Refers to `"Rwanda National Defence College (NDC)"` rather than India's NDC.
- **`task1_dev_0010` (`NDC`, len=388):** Contains an unescaped HTML entity (`&amp;`) and is a near-exact duplicate of `task1_train_0087`.

### 3.2 Short, Incomplete, or Vague Contexts Across Full Dataset

`45` examples across the dataset are `< 70` characters or truncated/pronominal fragments. Key examples needing review/replacement:

- **Incomplete / truncated sentences:** `task1_train_0003` (`AoN`, `"role of the ship, on which the AoN was accorded."`), `task1_train_0094` (`MoD`, ends at `"dt."`), `task1_train_0190` (`BRO`, truncated at `"so"`), `task1_dev_0016` (`MoD`, truncated at `"for"`).
- **Vague pronominal references without antecedent:** `task1_train_0010` (`RFP`, `"These have to be adequately mentioned in RFP."`).
- **Heading/list/signature fragments:** `task1_train_0033` (`ToT`), `task1_train_0046` (`TDF`), `task1_train_0084` (`AoN`), `task1_train_0101` (`MoD`), `task1_train_0150` (`DDR&D`), `task1_train_0189` (`BRO`), `task1_train_0192` (`MRLS`), `task1_train_0194` (`GoI`), `task1_dev_0005` (`ESP`), `task1_dev_0006` (`MRLS`), `task1_dev_0033` (`DAP`).

---

## 4. Exact & Near-Duplicate Contexts (Check 5)

### 4.1 Exact Same `input_context` Shared Across Different Acronyms (`6` groups)

- `task1_train_0065` (`DGAQA`) & `task1_train_0067` (`CEMILAC`)
- `task1_train_0155` (`CKD`) & `task1_train_0156` (`IM`)
- `task1_train_0171` (`LRU`) & `task1_train_0172` (`SRU`)
- `task1_train_0204` (`AoN`) & `task1_train_0206` (`DPB`)
- `task1_dev_0022` (`NCC`), `task1_dev_0024` (`AFMS`), `task1_dev_0026` (`DGAFMS`)
- `task1_dev_0023` (`AFMS`), `task1_dev_0025` (`DGAFMS`)

### 4.2 Near-Duplicate Contexts Between Train and Dev (`SequenceMatcher >= 0.85`, `6` pairs)

1. **`task1_train_0087` & `task1_dev_0010` (`NDC`, similarity `0.995`):** Same PIB sentence (`2026-11-26_ndc_66th_course_convocation.txt`) duplicated in source text with `&amp;` — **train/dev leakage**.
2. **`task1_train_0109` & `task1_dev_0015` (`CNC`, similarity `0.984`):** Near-identical DAP 2020 checklist bullets on pp. `353` and `354`.
3. **`task1_train_0162` & `task1_dev_0015` (`CNC`, similarity `0.903`):** Near-identical DAP 2020 checklist bullets on pp. `33` and `354`.
4. **`task1_train_0106` & `task1_dev_0006` (`MRLS`, similarity `0.922`):** Near-identical DAP 2020 `MRLS` list headings on pp. `256` and `148`.
5. **`task1_train_0192` & `task1_dev_0006` (`MRLS`, similarity `0.958`):** Near-identical DAP 2020 `MRLS` list headings on pp. `269` and `148`.
6. **`task1_train_0104` & `task1_dev_0018` (`DDR&D`, similarity `0.903`):** Parallel `"It was inaugurated by Secretary DDR&D and Chairman DRDO..."` sentences in `mod_annual_report_2024_25.pdf`.
