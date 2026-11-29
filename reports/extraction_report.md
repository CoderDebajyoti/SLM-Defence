# PDF Extraction & Safety Audit Report

- **Generated:** 2026-11-29 15:06:23 UTC
- **Extractor:** `src/document_processing/pdf_extractor.py` (`pdfplumber`)
- **OCR Performed:** No (OCR-candidate / image-only empty pages are reported separately below).
- **Safety Policy:** Empty pages and safety-flagged pages are excluded from all processed outputs under `data/processed/` so they cannot enter downstream training datasets.

## Summary Table

| Document | Total pages | Retained pages | Safety-excluded (Requires manual review) | Empty pages (omitted) | Low-text retained (<80 chars) | Image-bearing empty pages (OCR candidates) | Retained clean chars | Status |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| `dap_2020` | 691 | 675 | 2 | 14 | 10 | 3 | 1,337,435 | Success |
| `mod_annual_report_2024_25` | 282 | 256 | 8 | 18 | 2 | 10 | 489,312 | Success |
| `standing_committee_defence_18ls_report_19` | 151 | 149 | 2 | 0 | 0 | 0 | 272,003 | Success |

## Document Details & Safety Exclusions

### `dap_2020` (`data/raw/dap_2020.pdf`)
- **Processed outputs (retained pages only):** `data/processed/dap_2020_pages.jsonl`, `data/processed/dap_2020.txt`
- **Retained pages:** 675 / 691
- **Excluded pages requiring manual review (2):** Page 113: Requires manual review (weapons_munitions_terms); Page 143: Requires manual review (weapons_munitions_terms)
- **Empty pages omitted (14):** 1, 3, 4, 31, 179, 337, 393, 407, 419, 550, 580, 616, 624, 644
- **Image-bearing empty pages / OCR candidates (3):** 1, 3, 4
- **Retained low-text pages (<80 chars, 10):** 11, 180, 336, 408, 418, 549, 581, 617, 623, 645
- **Pages with `(cid:...)` artefacts cleaned (230):** 15, 17, 21, 22, 25, 27, 42, 43, 44, 46, 63, 65, 69, 70, 85, 86, 88, 145, 164, 165, 166, 170, 187, 192, 225, 226, 238, 274, 279, 285, ... (230 total)

### `mod_annual_report_2024_25` (`data/raw/mod_annual_report_2024_25.pdf`)
- **Processed outputs (retained pages only):** `data/processed/mod_annual_report_2024_25_pages.jsonl`, `data/processed/mod_annual_report_2024_25.txt`
- **Retained pages:** 256 / 282
- **Excluded pages requiring manual review (8):** Page 234: Requires manual review (weapons_munitions_terms); Page 236: Requires manual review (weapons_munitions_terms); Page 238: Requires manual review (weapons_munitions_terms); Page 240: Requires manual review (weapons_munitions_terms); Page 241: Requires manual review (weapons_munitions_terms); Page 244: Requires manual review (weapons_munitions_terms); Page 246: Requires manual review (weapons_munitions_terms); Page 248: Requires manual review (weapons_munitions_terms)
- **Empty pages omitted (18):** 1, 2, 3, 9, 10, 107, 108, 129, 130, 225, 226, 259, 260, 268, 269, 270, 281, 282
- **Image-bearing empty pages / OCR candidates (10):** 1, 2, 9, 107, 129, 225, 259, 269, 281, 282
- **Retained low-text pages (<80 chars, 2):** 279, 280
- **Pages with `(cid:...)` artefacts cleaned (0):** None

### `standing_committee_defence_18ls_report_19` (`data/raw/standing_committee_defence_18ls_report_19.pdf`)
- **Processed outputs (retained pages only):** `data/processed/standing_committee_defence_18ls_report_19_pages.jsonl`, `data/processed/standing_committee_defence_18ls_report_19.txt`
- **Retained pages:** 149 / 151
- **Excluded pages requiring manual review (2):** Page 92: Requires manual review (weapons_munitions_terms); Page 93: Requires manual review (weapons_munitions_terms)
- **Empty pages omitted (0):** None
- **Image-bearing empty pages / OCR candidates (0):** None
- **Retained low-text pages (<80 chars, 0):** None
- **Pages with `(cid:...)` artefacts cleaned (11):** 12, 13, 23, 24, 29, 30, 63, 81, 82, 90, 91
