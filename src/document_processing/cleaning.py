"""Text cleaning and safety-review flagging helpers for extracted PDF pages."""

from __future__ import annotations

import re
import unicodedata
from collections import Counter

_CID_PATTERN = re.compile(r"\(cid:\d+\)")
_CONTROL_CHARS = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")
_PAGE_NUMBER_LINE = re.compile(
    r"^(?:page\s*\d+(?:\s*of\s*\d+)?|\d{1,4}|[ivxlcdm]{1,7})$",
    re.IGNORECASE,
)
_MOD_AR_FOOTER = re.compile(
    r"^(?:MinistRy\s+of\s+Defence\s*)?(?:\d{1,4}\s+)?AnnuAl\s+RepoRt\s+2024-25(?:\s*\d{1,4}|\s*\([ivxlcdm]+\))?$",
    re.IGNORECASE,
)
_MOD_AR_HEADER_GARBLED = re.compile(
    r"^(?:MinistRy\s+of\s+Defence|.*Minis.*Def.*|.*AnnuAl\s+RepoRt\s+2024-25.*)$"
)

# Conservative keyword patterns for flagging potentially out-of-scope / sensitive
# sections for manual review (does not remove policy text; only flags pages).
_SAFETY_REVIEW_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    (
        "weapons_munitions_terms",
        re.compile(
            r"\b(?:warhead|propellant|detonator|explosive\s+composition|firing\s+mechanism|bomb\s+assembly|cbrn|chemical\s+agent|biological\s+agent|radiological\s+weapon)\b",
            re.IGNORECASE,
        ),
    ),
    (
        "targeting_guidance_terms",
        re.compile(
            r"\b(?:fire[- ]control\s+algorithm|terminal\s+guidance\s+law|seeker\s+calibration|target\s+coordinates)\b",
            re.IGNORECASE,
        ),
    ),
    (
        "operational_deployment_terms",
        re.compile(
            r"\b(?:troop\s+deployment\s+coordinates|classified\s+order\s+of\s+battle|forward\s+post\s+coordinates|live\s+deployment\s+schedule)\b",
            re.IGNORECASE,
        ),
    ),
]


def detect_repeated_edge_lines(
    raw_pages: list[str],
    min_ratio: float = 0.08,
    min_count: int = 5,
    edge_window: int = 2,
) -> set[str]:
    """Detect lines that repeatedly appear at the top or bottom of pages."""
    if not raw_pages:
        return set()

    threshold = max(min_count, int(len(raw_pages) * min_ratio))
    counts: Counter[str] = Counter()

    for page_text in raw_pages:
        lines = [ln.strip() for ln in page_text.splitlines() if ln.strip()]
        if not lines:
            continue
        edge_lines = set(lines[:edge_window] + lines[-edge_window:])
        for ln in edge_lines:
            # Never mark long body sentences as headers/footers.
            if len(ln) <= 100:
                counts[ln] += 1

    return {ln for ln, cnt in counts.items() if cnt >= threshold}


def _is_edge_artefact(line: str, repeated_edge_lines: set[str]) -> bool:
    """Return True if a top/bottom line is a page number or running header/footer."""
    if line in repeated_edge_lines:
        return True
    if _PAGE_NUMBER_LINE.match(line):
        return True
    if _MOD_AR_FOOTER.match(line):
        return True
    if len(line) <= 90 and _MOD_AR_HEADER_GARBLED.match(line) and (
        "MinistRy" in line or "AnnuAl RepoRt" in line or "DEfENcE" in line
    ):
        return True
    return False


def clean_page_text(
    raw_text: str,
    repeated_edge_lines: set[str] | None = None,
) -> tuple[str, dict[str, int]]:
    """Clean extraction artefacts and running headers/footers from one page.

    Args:
        raw_text: Raw text extracted from a single PDF page.
        repeated_edge_lines: Candidate running header/footer lines across the document.

    Returns:
        Tuple of (cleaned_text, stats_dict).
    """
    repeated = repeated_edge_lines or set()
    stats = {"cid_replaced": 0, "edge_lines_removed": 0}

    if not raw_text:
        return "", stats

    # Normalize compatibility ligatures (e.g., fi/fl) while preserving text.
    text = unicodedata.normalize("NFKC", raw_text)
    text = _CONTROL_CHARS.sub("", text)

    text, cid_count = _CID_PATTERN.subn(" ", text)
    stats["cid_replaced"] = cid_count

    lines = [re.sub(r"[ \t]+", " ", ln).strip() for ln in text.splitlines()]
    lines = [ln for ln in lines if ln]

    # Strip repeated headers/footers and standalone page numbers only from page edges
    # (up to 3 lines from top and 3 lines from bottom) to avoid removing body content.
    start = 0
    while start < len(lines) and start < 3 and _is_edge_artefact(lines[start], repeated):
        stats["edge_lines_removed"] += 1
        start += 1

    end = len(lines)
    removed_bottom = 0
    while end > start and removed_bottom < 3 and _is_edge_artefact(lines[end - 1], repeated):
        stats["edge_lines_removed"] += 1
        end -= 1
        removed_bottom += 1

    cleaned_lines = lines[start:end]
    return "\n".join(cleaned_lines), stats


def flag_safety_review(text: str) -> list[str]:
    """Flag pages containing terms that warrant manual safety/scope review."""
    if not text:
        return []
    return [name for name, pattern in _SAFETY_REVIEW_PATTERNS if pattern.search(text)]
