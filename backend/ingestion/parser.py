"""PDF parser using PyMuPDF — extracts text, page numbers, section headings, and title."""

import re
from dataclasses import dataclass, field
from typing import Optional

import fitz  # PyMuPDF


@dataclass
class ParsedPage:
    """Represents a single parsed page from a PDF."""
    page_number: int
    text: str
    sections: list[str] = field(default_factory=list)


@dataclass
class ParsedDocument:
    """Represents a fully parsed PDF document."""
    title: str
    pages: list[ParsedPage]
    full_text: str
    page_count: int
    doc_type: str  # contract | judgment | brief | compliance | other


def classify_document(text_preview: str) -> str:
    """Classify document type using keyword heuristics on first 500 chars."""
    preview = text_preview[:500].lower()

    # Judgment indicators
    judgment_keywords = ["petitioner", "respondent", "hon'ble", "coram", "honourable",
                         "court", "judgment", "order dated", "bench"]
    if sum(1 for k in judgment_keywords if k in preview) >= 2:
        return "judgment"

    # Brief indicators
    brief_keywords = ["writ petition", "memorandum of appeal", "petition",
                      "special leave petition", "appeal no"]
    if any(k in preview for k in brief_keywords):
        return "brief"

    # Compliance indicators
    compliance_keywords = ["sebi", "rbi", "compliance", "regulation", "regulatory",
                           "audit report", "circular"]
    if sum(1 for k in compliance_keywords if k in preview) >= 2:
        return "compliance"

    # Contract indicators
    contract_keywords = ["whereas", "agreement", "party of the first", "hereinafter",
                         "terms and conditions", "contract", "executed", "between"]
    if sum(1 for k in contract_keywords if k in preview) >= 2:
        return "contract"

    return "other"


def extract_sections(page: fitz.Page) -> list[str]:
    """Extract section headings from a page using font-size heuristics."""
    sections = []
    blocks = page.get_text("dict", flags=fitz.TEXT_PRESERVE_WHITESPACE)["blocks"]

    for block in blocks:
        if "lines" not in block:
            continue
        for line in block["lines"]:
            line_text = ""
            max_font_size = 0
            is_bold = False

            for span in line["spans"]:
                line_text += span["text"]
                max_font_size = max(max_font_size, span["size"])
                if "bold" in span["font"].lower():
                    is_bold = True

            cleaned = line_text.strip()
            if not cleaned or len(cleaned) < 3 or len(cleaned) > 200:
                continue

            # Heading heuristic: larger font or bold text that looks like a heading
            if max_font_size >= 13 or (is_bold and max_font_size >= 11):
                # Skip if it looks like body text (too long or has many commas)
                if len(cleaned) < 100 and cleaned.count(",") < 3:
                    sections.append(cleaned)

    return sections


def extract_title(pages: list[ParsedPage], filename: str) -> str:
    """Extract document title from the first page or fall back to filename."""
    if pages and pages[0].sections:
        return pages[0].sections[0]

    # Fall back to filename without extension
    title = re.sub(r"\.pdf$", "", filename, flags=re.IGNORECASE)
    title = title.replace("_", " ").replace("-", " ")
    return title


def parse_pdf(file_path: str, filename: str = "") -> ParsedDocument:
    """Parse a PDF file and extract structured content.

    Args:
        file_path: Path to the PDF file
        filename: Original filename for title fallback

    Returns:
        ParsedDocument with extracted text, sections, and metadata
    """
    doc = fitz.open(file_path)
    pages = []
    full_text_parts = []

    for page_num in range(len(doc)):
        page = doc[page_num]
        text = page.get_text("text")
        sections = extract_sections(page)

        parsed_page = ParsedPage(
            page_number=page_num + 1,  # 1-indexed
            text=text.strip(),
            sections=sections,
        )
        pages.append(parsed_page)
        full_text_parts.append(text.strip())

    doc.close()

    full_text = "\n\n".join(full_text_parts)
    title = extract_title(pages, filename or file_path.split("/")[-1])
    doc_type = classify_document(full_text)

    return ParsedDocument(
        title=title,
        pages=pages,
        full_text=full_text,
        page_count=len(pages),
        doc_type=doc_type,
    )
