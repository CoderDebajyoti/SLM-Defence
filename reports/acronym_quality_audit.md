# Acronym Candidate Quality Audit Report (Task 1)

## 1. Audit Summary & Counts

- **Source file audited:** `data/processed/acronym_candidates.jsonl` (preserved unmodified)
- **Audited output file:** `data/processed/acronym_candidates_audited.jsonl`
- **Total entries:** `59`
- **Verified entries:** `58`
- **Unresolved entries:** `1` (`OTE`)
- **Duplicate entries:** `0`
- **Inconsistent expansions:** `0` (`43` DAP 2020 Appendix T expansions match pages `334–335` verbatim; `16` additional institutional terms match their cited official sources)
- **Corrected entries:** `9` (`IP`, `IDDM`, `DOAS`, `DIAT`, `CEMILAC`, `BRO`, `DMA`, `DDP`, `NDC`)
- **Genuinely ambiguous entries (`ambiguity_flag: true`):** `15` (`AMC`, `ATP`, `CNC`, `DAC`, `EMI`, `ESP`, `FET`, `IC`, `IM`, `IP`, `LRU`, `MRLS`, `PA`, `DMA`, `NDC`)

## 2. Corrections Made (`9` entries)

1. **`IP` (`Integrity Pact`):** Resolved from `unresolved` to `verified` using `data/raw/dap_2020.pdf` **page 324** (`"12.4 If any complaint with regard to violation of the IP is received by the buyer in a procurement case, the buyer shall refer the complaint to the Independent Monitors for their comments/enquiry."`).
2. **`IDDM` (`Indigenously Designed & Developed Manufactured`):** Removed prepended DRDO website banner/navigation text in `data/raw/drdo/drdo_startups_support_initiative.txt`.
3. **`DOAS` (`Design Organization Approval Scheme`):** Removed prepended DRDO menu text and replaced with the clean definition sentence from `data/raw/drdo/drdo_certification_services.txt`.
4. **`DIAT` (`Defence Institute of Advanced Technology`):** Replaced diagram/org-chart text (`mod_annual_report_2024_25.pdf` p. 8) with clean prose from `data/raw/pib/2026-11-29_diat_pune_15th_convocation.txt`.
5. **`CEMILAC` (`Centre for Military Airworthiness and Certification`):** Replaced diagram/org-chart text (`mod_annual_report_2024_25.pdf` p. 8) with clean prose from `data/raw/drdo/drdo_certification_services.txt`.
6. **`BRO`, `DMA`, `DDP`, `NDC`:** Stripped InDesign doubled-letter heading artefacts (`BBOORRDDEERR...`, `DDEEPPAARRTTMMEENNTT...`, `NATIONAMlin...`) from the start of each `mod_annual_report_2024_25.pdf` sentence.

## 3. Ambiguity Audit (`15` entries)

All `15` entries with `ambiguity_flag: true` were verified to have `context_sentence` values that clearly establish the defence-specific interpretation:
- **Verified alternative meanings within local official sources (`2`):**
  - `AMC`: `Annual Maintenance Contract` (`dap_2020.pdf` p. 35) vs `Army Medical Corps` (`mod_annual_report_2024_25.pdf` p. 45).
  - `IP`: `Integrity Pact` (`dap_2020.pdf` p. 324) vs `Intellectual Property` (`dap_2020.pdf` p. 24).
- **Remaining `13` ambiguous entries (`ATP`, `CNC`, `DAC`, `EMI`, `ESP`, `FET`, `IC`, `IM`, `LRU`, `MRLS`, `PA`, `DMA`, `NDC`):** Context sentences clearly demonstrate defence procurement/institutional usage; `civilian_alternative` is marked `"Not verified from local sources"` rather than inventing external meanings.

## 4. Unresolved Entry (`1` entry)

- **`OTE` (`Open Tender Enquiry`):** Retained as `verification_status: "unresolved"` (`data/processed/dap_2020_pages.jsonl`, page `335`). No standalone `OTE` token appeared in prose sentences across the retained corpus (only `"Open Tendering"` on `dap_2020.pdf` page `96`).
