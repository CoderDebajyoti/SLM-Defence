# Task 1 Contextual Dataset Report

## 1. Overview & Validation

- **Approved acronym reference:** `data/processed/acronym_candidates_final.jsonl` (`58` verified acronyms used; `1` unresolved excluded: `OTE`)
- **Total examples generated:** `245`
- **Train split (`data/processed/task1_train.jsonl`):** `208` examples
- **Dev split (`data/processed/task1_dev.jsonl`):** `37` examples
- **Acronyms with >= 1 example:** `57` / `58`
- **Acronyms with 0 suitable examples:** `1` (IP)
- **JSONL / Schema & Leakage Validation:** **PASSED** (`0` duplicates, `0` `OTE` entries, `0` safety-excluded pages, `0` train/dev passage overlap).

## 2. Examples per Source Document

| Source document | Examples |
| --- | ---: |
| `data/raw/dap_2020.pdf` | 128 |
| `data/raw/drdo/about_drdo_organisation_overview.txt` | 1 |
| `data/raw/drdo/drdo_certification_services.txt` | 7 |
| `data/raw/drdo/drdo_corporate_clusters.txt` | 1 |
| `data/raw/drdo/drdo_startups_support_initiative.txt` | 1 |
| `data/raw/mod_annual_report_2024_25.pdf` | 70 |
| `data/raw/pib/2026-11-02_mod_grse_gsl_next_gen_corvettes_contracts.txt` | 1 |
| `data/raw/pib/2026-11-26_ndc_66th_course_convocation.txt` | 3 |
| `data/raw/pib/2026-11-29_diat_pune_15th_convocation.txt` | 5 |
| `data/raw/standing_committee_defence_18ls_report_19.pdf` | 28 |

## 3. Examples per Acronym

| Acronym | Train | Dev | Total |
| --- | ---: | ---: | ---: |
| `AMC` | 3 | 0 | 3 |
| `AoN` | 6 | 0 | 6 |
| `ATP` | 3 | 0 | 3 |
| `CAMC` | 2 | 1 | 3 |
| `CKD` | 3 | 0 | 3 |
| `CNC` | 3 | 1 | 4 |
| `DAC` | 5 | 1 | 6 |
| `DGAQA` | 5 | 1 | 6 |
| `DGNAI` | 1 | 2 | 3 |
| `DGQA` | 4 | 2 | 6 |
| `DPB` | 5 | 1 | 6 |
| `DAP` | 4 | 2 | 6 |
| `DRDO` | 6 | 0 | 6 |
| `EMC` | 3 | 0 | 3 |
| `EMI` | 2 | 1 | 3 |
| `EPP` | 3 | 0 | 3 |
| `ESP` | 2 | 1 | 3 |
| `FET` | 3 | 0 | 3 |
| `GoI` | 5 | 1 | 6 |
| `IC` | 3 | 1 | 4 |
| `ICG` | 6 | 0 | 6 |
| `IDDM` | 1 | 2 | 3 |
| `IM` | 2 | 1 | 3 |
| `IP` | 0 | 0 | 0 |
| `IPBG` | 3 | 0 | 3 |
| `LRU` | 4 | 0 | 4 |
| `MET` | 3 | 0 | 3 |
| `MoD` | 5 | 1 | 6 |
| `MRLS` | 2 | 1 | 3 |
| `M-ToT` | 1 | 0 | 1 |
| `NCNC` | 3 | 0 | 3 |
| `OEM` | 3 | 0 | 3 |
| `PA` | 5 | 0 | 5 |
| `PCIP` | 2 | 1 | 3 |
| `QA` | 4 | 0 | 4 |
| `RFP` | 6 | 0 | 6 |
| `SPB` | 3 | 0 | 3 |
| `SHQ` | 3 | 0 | 3 |
| `SKD` | 2 | 1 | 3 |
| `SRU` | 1 | 0 | 1 |
| `TEC` | 3 | 0 | 3 |
| `ToT` | 6 | 0 | 6 |
| `BRO` | 5 | 1 | 6 |
| `NCC` | 2 | 2 | 4 |
| `DPSU` | 5 | 1 | 6 |
| `DGR` | 6 | 0 | 6 |
| `AFMS` | 1 | 4 | 5 |
| `ECHS` | 6 | 0 | 6 |
| `DGAFMS` | 3 | 2 | 5 |
| `DMA` | 4 | 1 | 5 |
| `DDP` | 6 | 0 | 6 |
| `DDR&D` | 5 | 1 | 6 |
| `DIAT` | 2 | 1 | 3 |
| `NDC` | 5 | 1 | 6 |
| `TDF` | 6 | 0 | 6 |
| `CEMILAC` | 5 | 0 | 5 |
| `DOAS` | 3 | 0 | 3 |
| `iDEX` | 5 | 1 | 6 |
