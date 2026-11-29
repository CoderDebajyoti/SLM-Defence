# Acronym Candidate Dataset Report (Task 1)

## 1. Extraction Method

- **Primary Glossary Source:** `data/processed/dap_2020_pages.jsonl` — **Appendix T (GLOSSARY)** on **pages 334–335** (`43` official acronym–expansion pairs extracted verbatim as written in DAP 2020).
- **Additional Safe Sources:**
  - `data/processed/mod_annual_report_2024_25_pages.jsonl`
  - `data/processed/standing_committee_defence_18ls_report_19_pages.jsonl`
  - `data/raw/pib/*.txt` (10 Ministry of Defence PIB releases)
  - `data/raw/drdo/*.txt` (5 DRDO institutional/scheme pages)
- **Contextual Sentence Selection & Safety Filtering:**
  - All PDF inputs were read from `data/processed/*_pages.jsonl`, which already exclude empty pages and the `12` safety-flagged pages (`dap_2020`: 113, 143; `mod_annual_report_2024_25`: 234, 236, 238, 240, 241, 244, 246, 248; `standing_committee_defence_18ls_report_19`: 92, 93).
  - Contextual sentences were matched deterministically using standalone-token regex and defence-domain context checks; no expansions, meanings, or synthetic examples were invented or LLM-generated.
  - `16` additional verified institutional/policy acronyms (`BRO`, `NCC`, `DPSU`, `DGR`, `AFMS`, `ECHS`, `DGAFMS`, `DMA`, `DDP`, `DDR&D`, `DIAT`, `NDC`, `TDF`, `CEMILAC`, `DOAS`, `iDEX`) were paired with contextual sentences from the additional safe sources.
- **Output File:** `data/processed/acronym_candidates.jsonl`

## 2. Dataset Counts & Source Coverage

- **Total candidate entries:** `59` (`43` from DAP 2020 Appendix T + `16` from additional safe sources)
- **Verified entries:** `57`
- **Unresolved entries:** `2`
- **Ambiguous entries (`ambiguity_flag: true`):** `15`

### Source Distribution (by `source_document`)

| Source document | Entry count | Notes |
| --- | ---: | --- |
| `data/raw/mod_annual_report_2024_25.pdf` | 31 | Contextual sentences from retained Annual Report 2024–25 pages |
| `data/raw/dap_2020.pdf` | 23 | Contextual sentences from retained DAP 2020 body pages |
| `data/processed/dap_2020_pages.jsonl` | 2 | Unresolved DAP 2020 Appendix T entries (`IP`, `OTE`) |
| `data/raw/drdo/drdo_certification_services.txt` | 1 | `DOAS` contextual sentence |
| `data/raw/drdo/drdo_startups_support_initiative.txt` | 1 | `IDDM` contextual sentence |
| `data/raw/standing_committee_defence_18ls_report_19.pdf` | 1 | `PA` contextual sentence |

## 3. Ambiguous Cases (`15` entries)

Terms with overlapping meanings outside defence (or multiple meanings within defence) were flagged `ambiguity_flag: true` and verified against defence-specific context:
- **DAP 2020 terms (`13`):** `AMC` (Annual Maintenance Contract — disambiguated from Army Medical Corps), `ATP`, `CNC`, `DAC`, `EMI`, `ESP`, `FET`, `IC`, `IM`, `IP`, `LRU`, `MRLS`, `PA`.
- **Additional institutional terms (`2`):** `DMA` (Department of Military Affairs), `NDC` (National Defence College).

## 4. Unresolved Entries (`2` entries)

The following `2` DAP 2020 Appendix T entries are retained with `verification_status: "unresolved"` and empty `context_sentence` because no clean standalone-token prose sentence passed the disambiguation/prose filters across the retained corpus:
- **`IP`** (`Integrity Pact`, DAP 2020 Appendix T, page 334) — `ambiguity_flag: true`; occurrences in retained prose required stronger disambiguation from `Intellectual Property` / `IPBG`.
- **`OTE`** (`Open Tender Enquiry`, DAP 2020 Appendix T, page 335) — `ambiguity_flag: false`; appeared primarily in tabular/abbreviated schedules rather than standalone prose sentences.
