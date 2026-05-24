"""Agent 1 – Extract raw text from a PDF, preserving table structure.
Falls back to Claude Vision for scanned/image-only PDFs."""
import io
import base64
import pdfplumber
import fitz  # pymupdf
import anthropic
from anthropic.types import ImageBlockParam, TextBlockParam, MessageParam, TextBlock
from graph.state import MedicalAnalysisState

_client = anthropic.Anthropic()

# Claude supports up to 20 images per request
_MAX_VISION_PAGES = 20

_VISION_SYSTEM_PROMPT = (
    "You are a medical document digitizer. "
    "Extract ALL text from the lab report page images exactly as written. "
    "Preserve table structure using pipe | delimiters for columns. "
    "Include every number, value, unit, reference range, and flag visible. "
    "Return plain text only — no commentary, no markdown fences."
)


def _extract_via_vision(pdf_bytes: bytes) -> tuple[str, int]:
    """Render PDF pages as images and send them to Claude Vision for OCR.
    Returns (extracted_text, pages_processed)."""
    doc = fitz.open(stream=pdf_bytes, filetype="pdf")
    total_pages = len(doc)
    pages_to_process = min(total_pages, _MAX_VISION_PAGES)

    content: list[ImageBlockParam | TextBlockParam] = []
    for page_num in range(pages_to_process):
        pix = doc[page_num].get_pixmap(matrix=fitz.Matrix(2, 2))  # 144 DPI
        b64 = base64.standard_b64encode(pix.tobytes("png")).decode()
        content.append(ImageBlockParam(
            type="image",
            source={"type": "base64", "media_type": "image/png", "data": b64},
        ))
        content.append(TextBlockParam(type="text", text=f"[Page {page_num + 1}]"))

    doc.close()

    content.append(TextBlockParam(
        type="text",
        text=(
            "Extract all text and tables from these lab report pages. "
            "Use pipe | delimiters for table columns. "
            "Include all parameter names, values, units, reference ranges, and flags."
        ),
    ))

    messages: list[MessageParam] = [{"role": "user", "content": content}]
    response = _client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=8192,
        system=_VISION_SYSTEM_PROMPT,
        messages=messages,
    )
    first_block = response.content[0]
    extracted = first_block.text if isinstance(first_block, TextBlock) else ""
    return extracted, pages_to_process


def pdf_extractor_node(state: MedicalAnalysisState) -> dict:
    try:
        text_parts: list[str] = []

        with pdfplumber.open(io.BytesIO(state["pdf_bytes"])) as pdf:
            num_pages = len(pdf.pages)
            for page_num, page in enumerate(pdf.pages, 1):
                page_text = page.extract_text() or ""

                table_texts: list[str] = []
                for table in page.extract_tables():
                    rows = [
                        " | ".join(cell.strip() if cell else "" for cell in row)
                        for row in table
                    ]
                    table_texts.append("\n".join(rows))

                combined = page_text
                if table_texts:
                    combined += "\n\n[TABLES]\n" + "\n\n".join(table_texts)

                if combined.strip():
                    text_parts.append(f"--- Page {page_num} ---\n{combined}")

        full_text = "\n\n".join(text_parts).strip()

        if full_text:
            return {
                "pdf_text": full_text,
                "error": None,
                "processing_steps": [
                    f"pdf_extractor: extracted {len(full_text)} chars from "
                    f"{num_pages} page(s) (text-based PDF)"
                ],
            }

        # No text layer found — fall back to Claude Vision OCR
        vision_text, pages_processed = _extract_via_vision(state["pdf_bytes"])

        if not vision_text.strip():
            return {
                "pdf_text": "",
                "error": "Could not extract any text from the PDF. The file may be corrupt or blank.",
                "processing_steps": ["pdf_extractor: failed – no text found via pdfplumber or vision"],
            }

        suffix = f" (first {pages_processed} of {num_pages})" if num_pages > pages_processed else ""
        return {
            "pdf_text": vision_text,
            "error": None,
            "processing_steps": [
                f"pdf_extractor: extracted {len(vision_text)} chars via Claude Vision "
                f"({pages_processed} page(s){suffix}, scanned PDF)"
            ],
        }

    except Exception as exc:
        return {
            "pdf_text": "",
            "error": f"PDF extraction error: {exc}",
            "processing_steps": [f"pdf_extractor: exception – {exc}"],
        }
