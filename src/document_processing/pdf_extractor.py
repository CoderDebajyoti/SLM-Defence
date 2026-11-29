"""Reusable page-by-page PDF text extraction pipeline for SLM-Defence."""

from __future__ import annotations

import argparse
import json
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Sequence

import pdfplumber

from src.document_processing.cleaning import (
    clean_page_text,
    detect_repeated_edge_lines,
    flag_safety_review,
)

DEFAULT_PDF_PATHS: tuple[Path, ...] = (
    Path("data/raw/dap_2020.pdf"),
    Path("data/raw/mod_annual_report_2024_25.pdf"),
    Path("data/raw/standing_committee_defence_18ls_report_19.pdf"),
)


@dataclass(frozen=True)
class ExtractionConfig:
    """Configuration for PDF text extraction."""

    output_dir: Path = Path("data/processed")
    report_path: Path = Path("reports/extraction_report.md")
    low_text_threshold: int = 80
    save_jsonl: bool = True
    save_txt: bool = True


@dataclass
class PageRecord:
    """Extracted text and metadata for a single retained PDF page."""

    document_name: str
    source_path: str
    page_number: int
    status: str  # "extracted", "low_text"
    raw_char_count: int
    clean_char_count: int
    cid_artefacts_replaced: int
    edge_lines_removed: int
    has_images: bool
    text: str = ""


@dataclass
class DocumentExtractionResult:
    """Summary and extracted pages for a single PDF document."""

    document_name: str
    source_path: str
    total_pages: int
    retained_pages: int
    low_text_pages: list[int]
    empty_pages: list[int]
    ocr_candidate_pages: list[int]
    cid_artefact_pages: list[int]
    excluded_pages: dict[int, str] = field(default_factory=dict)
    total_clean_chars: int = 0
    jsonl_output: str | None = None
    txt_output: str | None = None
    error: str | None = None


def extract_pdf(pdf_path: Path, config: ExtractionConfig | None = None) -> DocumentExtractionResult:
    """Extract and clean text page-by-page from a single PDF file.

    Pages that are empty or flagged by safety/scope checks are excluded from all
    processed training-ready outputs so they cannot enter downstream datasets.
    """
    cfg = config or ExtractionConfig()
    cfg.output_dir.mkdir(parents=True, exist_ok=True)
    doc_name = pdf_path.stem

    try:
        with pdfplumber.open(pdf_path) as pdf:
            raw_texts: list[str] = []
            page_has_images: list[bool] = []
            for page in pdf.pages:
                raw_texts.append(page.extract_text() or "")
                page_has_images.append(bool(page.images))
    except Exception as exc:
        return DocumentExtractionResult(
            document_name=doc_name,
            source_path=pdf_path.as_posix(),
            total_pages=0,
            retained_pages=0,
            low_text_pages=[],
            empty_pages=[],
            ocr_candidate_pages=[],
            cid_artefact_pages=[],
            excluded_pages={},
            total_clean_chars=0,
            error=str(exc),
        )

    repeated_edges = detect_repeated_edge_lines(raw_texts)
    retained_records: list[PageRecord] = []
    low_text_pages: list[int] = []
    empty_pages: list[int] = []
    ocr_candidate_pages: list[int] = []
    cid_artefact_pages: list[int] = []
    excluded_pages: dict[int, str] = {}
    total_clean_chars = 0

    for idx, raw_text in enumerate(raw_texts, start=1):
        cleaned_text, stats = clean_page_text(raw_text, repeated_edges)
        raw_len = len(raw_text.strip())
        clean_len = len(cleaned_text)
        has_images = page_has_images[idx - 1]
        flags = flag_safety_review(cleaned_text)

        if stats["cid_replaced"] > 0:
            cid_artefact_pages.append(idx)

        if clean_len == 0:
            empty_pages.append(idx)
            if has_images:
                ocr_candidate_pages.append(idx)
            continue

        if flags:
            excluded_pages[idx] = f"Requires manual review ({', '.join(flags)})"
            continue

        status = "low_text" if clean_len < cfg.low_text_threshold else "extracted"
        if status == "low_text":
            low_text_pages.append(idx)

        total_clean_chars += clean_len
        retained_records.append(
            PageRecord(
                document_name=doc_name,
                source_path=pdf_path.as_posix(),
                page_number=idx,
                status=status,
                raw_char_count=raw_len,
                clean_char_count=clean_len,
                cid_artefacts_replaced=stats["cid_replaced"],
                edge_lines_removed=stats["edge_lines_removed"],
                has_images=has_images,
                text=cleaned_text,
            )
        )

    jsonl_path_str: str | None = None
    txt_path_str: str | None = None

    if cfg.save_jsonl:
        jsonl_path = cfg.output_dir / f"{doc_name}_pages.jsonl"
        with jsonl_path.open("w", encoding="utf-8") as f:
            for rec in retained_records:
                f.write(json.dumps(asdict(rec), ensure_ascii=False) + "\n")
        jsonl_path_str = jsonl_path.as_posix()

    if cfg.save_txt:
        txt_path = cfg.output_dir / f"{doc_name}.txt"
        with txt_path.open("w", encoding="utf-8") as f:
            for rec in retained_records:
                f.write(f"=== [{rec.document_name} | Page {rec.page_number} | status={rec.status}] ===\n")
                f.write(rec.text + "\n\n")
        txt_path_str = txt_path.as_posix()

    return DocumentExtractionResult(
        document_name=doc_name,
        source_path=pdf_path.as_posix(),
        total_pages=len(raw_texts),
        retained_pages=len(retained_records),
        low_text_pages=low_text_pages,
        empty_pages=empty_pages,
        ocr_candidate_pages=ocr_candidate_pages,
        cid_artefact_pages=cid_artefact_pages,
        excluded_pages=excluded_pages,
        total_clean_chars=total_clean_chars,
        jsonl_output=jsonl_path_str,
        txt_output=txt_path_str,
    )


def _format_page_list(pages: list[int], limit: int = 30) -> str:
    if not pages:
        return "None"
    if len(pages) <= limit:
        return ", ".join(str(p) for p in pages)
    head = ", ".join(str(p) for p in pages[:limit])
    return f"{head}, ... ({len(pages)} total)"


def write_extraction_report(results: Sequence[DocumentExtractionResult], report_path: Path) -> None:
    """Write a concise Markdown summary report for the extraction and safety audit run."""
    report_path.parent.mkdir(parents=True, exist_ok=True)
    run_ts = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")

    lines: list[str] = [
        "# PDF Extraction & Safety Audit Report",
        "",
        f"- **Generated:** {run_ts}",
        "- **Extractor:** `src/document_processing/pdf_extractor.py` (`pdfplumber`)",
        "- **OCR Performed:** No (OCR-candidate / image-only empty pages are reported separately below).",
        "- **Safety Policy:** Empty pages and safety-flagged pages are excluded from all processed outputs under `data/processed/` so they cannot enter downstream training datasets.",
        "",
        "## Summary Table",
        "",
        "| Document | Total pages | Retained pages | Safety-excluded (Requires manual review) | Empty pages (omitted) | Low-text retained (<80 chars) | Image-bearing empty pages (OCR candidates) | Retained clean chars | Status |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |",
    ]

    for res in results:
        status = "Success" if not res.error else f"Failed: {res.error}"
        lines.append(
            f"| `{res.document_name}` | {res.total_pages} | {res.retained_pages} | "
            f"{len(res.excluded_pages)} | {len(res.empty_pages)} | {len(res.low_text_pages)} | "
            f"{len(res.ocr_candidate_pages)} | {res.total_clean_chars:,} | {status} |"
        )

    lines.extend(["", "## Document Details & Safety Exclusions", ""])
    for res in results:
        lines.append(f"### `{res.document_name}` (`{res.source_path}`)")
        if res.error:
            lines.append(f"- **Error:** {res.error}")
            lines.append("")
            continue
        lines.append(f"- **Processed outputs (retained pages only):** `{res.jsonl_output}`, `{res.txt_output}`")
        lines.append(f"- **Retained pages:** {res.retained_pages} / {res.total_pages}")
        if res.excluded_pages:
            excl_desc = "; ".join(
                f"Page {pg}: {reason}" for pg, reason in sorted(res.excluded_pages.items())
            )
            lines.append(f"- **Excluded pages requiring manual review ({len(res.excluded_pages)}):** {excl_desc}")
        else:
            lines.append("- **Excluded pages requiring manual review (0):** None")
        lines.append(f"- **Empty pages omitted ({len(res.empty_pages)}):** {_format_page_list(res.empty_pages)}")
        lines.append(
            f"- **Image-bearing empty pages / OCR candidates ({len(res.ocr_candidate_pages)}):** "
            f"{_format_page_list(res.ocr_candidate_pages)}"
        )
        lines.append(f"- **Retained low-text pages (<80 chars, {len(res.low_text_pages)}):** {_format_page_list(res.low_text_pages)}")
        lines.append(f"- **Pages with `(cid:...)` artefacts cleaned ({len(res.cid_artefact_pages)}):** {_format_page_list(res.cid_artefact_pages)}")
        lines.append("")

    report_path.write_text("\n".join(lines), encoding="utf-8")


def extract_all_pdfs(
    pdf_paths: Sequence[Path] = DEFAULT_PDF_PATHS,
    config: ExtractionConfig | None = None,
) -> list[DocumentExtractionResult]:
    """Run extraction across all configured PDFs and write the summary report."""
    cfg = config or ExtractionConfig()
    results = [extract_pdf(Path(p), cfg) for p in pdf_paths]
    write_extraction_report(results, cfg.report_path)
    return results


def main() -> None:
    parser = argparse.ArgumentParser(description="Extract page-by-page text from raw Defence SLM PDFs.")
    parser.add_argument(
        "--pdfs",
        nargs="*",
        type=Path,
        default=list(DEFAULT_PDF_PATHS),
        help="PDF file paths to extract.",
    )
    parser.add_argument("--output-dir", type=Path, default=Path("data/processed"))
    parser.add_argument("--report-path", type=Path, default=Path("reports/extraction_report.md"))
    args = parser.parse_args()

    cfg = ExtractionConfig(output_dir=args.output_dir, report_path=args.report_path)
    results = extract_all_pdfs(args.pdfs, cfg)
    for res in results:
        print(
            f"{res.document_name}: total={res.total_pages}, retained={res.retained_pages}, "
            f"excluded={len(res.excluded_pages)}, empty={len(res.empty_pages)}, "
            f"low_text={len(res.low_text_pages)}, ocr_candidates={len(res.ocr_candidate_pages)}"
        )


if __name__ == "__main__":
    main()
