from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

import fitz

from app.config import settings


def _read_json(path: Path) -> Any:
    with path.open("r", encoding="utf-8") as file:
        return json.load(file)


def _normalise(text: str) -> str:
    text = text.replace("\u00ad", "")
    text = text.replace("\u2013", "-").replace("\u2014", "-")
    text = re.sub(r"[\t\f]+", " ", text)
    text = re.sub(r"[ ]{2,}", " ", text)
    text = re.sub(r"\n[ ]+", "\n", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def _split_text(text: str, max_chars: int = 1600) -> list[str]:
    """Split prose at paragraph boundaries and keep worked examples intact."""
    paragraphs = [
        paragraph.strip()
        for paragraph in re.split(r"\n\s*\n", text)
        if paragraph.strip()
    ]
    chunks: list[str] = []
    current: list[str] = []
    current_length = 0
    position = 0

    while position < len(paragraphs):
        paragraph = paragraphs[position]
        is_example_heading = bool(
            re.search(r"Worked Example\s*:", paragraph, flags=re.IGNORECASE)
        )

        if is_example_heading:
            if current:
                chunks.append("\n\n".join(current))
                current = []
                current_length = 0

            # The PDF stores these headings separately from the worked example body.
            example_parts = [paragraph]
            next_position = position + 1
            if (
                next_position < len(paragraphs)
                and len(paragraphs[next_position]) <= max_chars
            ):
                example_parts.append(paragraphs[next_position])
                position += 1

            chunks.append("\n\n".join(example_parts))
            position += 1
            continue

        paragraph_length = len(paragraph) + 2
        if current and current_length + paragraph_length > max_chars:
            chunks.append("\n\n".join(current))
            current = []
            current_length = 0

        current.append(paragraph)
        current_length += paragraph_length
        position += 1

    if current:
        chunks.append("\n\n".join(current))

    return [chunk for chunk in chunks if len(chunk.strip()) >= 35]


def load_curated() -> dict[str, Any]:
    return {
        "tables": _read_json(settings.curated_dir / "tables.json"),
        "figures": _read_json(settings.curated_dir / "figures.json"),
        "formulas": _read_json(settings.curated_dir / "formulas.json"),
        "page_sections": _read_json(settings.curated_dir / "page_sections.json"),
        "manifest": _read_json(settings.curated_dir / "source_manifest.json"),
    }


def _text_chunks(pdf_path: Path, sections: dict[str, str]) -> list[dict[str, Any]]:
    chunks: list[dict[str, Any]] = []

    with fitz.open(pdf_path) as pdf:
        if pdf.page_count != 48:
            raise ValueError(
                f"Expected the 48-page reference book, found {pdf.page_count} pages."
            )

        for page_number, page in enumerate(pdf, start=1):
            page_text = _normalise(page.get_text("text", sort=True))
            visible_lines = []
            for line in page_text.splitlines():
                cleaned_line = line.strip()
                if re.fullmatch(r"\d{1,3}", cleaned_line):
                    continue
                if cleaned_line.upper().startswith("CHAPTER ") and len(cleaned_line) < 90:
                    continue
                visible_lines.append(cleaned_line)

            body = _normalise("\n".join(visible_lines))
            for chunk_number, content in enumerate(_split_text(body), start=1):
                chunks.append(
                    {
                        "id": f"text-p{page_number}-c{chunk_number}",
                        "type": "text",
                        "label": "",
                        "page": page_number,
                        "section": sections.get(str(page_number), "Reference book"),
                        "caption": "",
                        "content": content,
                        "search_terms": [],
                    }
                )

    return chunks


def _table_chunks(records: list[dict[str, Any]]) -> list[dict[str, Any]]:
    chunks = []
    for record in records:
        columns = record["columns"]
        rows = [
            " | ".join(
                f"{column}: {value}"
                for column, value in zip(columns, row)
            )
            for row in record["rows"]
        ]
        content = (
            f"{record['label']}. {record['caption']}\n"
            f"Columns: {' | '.join(columns)}\n"
            "Rows (each row kept together):\n"
            + "\n".join(rows)
        )
        chunks.append(
            {
                "id": record["label"].replace(" ", "_"),
                "type": "table",
                "label": record["label"],
                "page": record["page"],
                "section": record["section"],
                "caption": record["caption"],
                "content": content,
                "search_terms": record.get("search_terms", []),
                "table": record,
            }
        )
    return chunks


def _figure_chunks(records: list[dict[str, Any]]) -> list[dict[str, Any]]:
    chunks = []
    for record in records:
        search_terms = record.get("search_terms", [])
        content = (
            f"{record['label']}. {record['caption']}\n"
            f"Visual description: {record['description']}\n"
            f"Search terms: {', '.join(search_terms)}"
        )
        chunks.append(
            {
                "id": record["label"].replace(" ", "_"),
                "type": "figure",
                "label": record["label"],
                "page": record["page"],
                "section": record["section"],
                "caption": record["caption"],
                "content": content,
                "search_terms": search_terms,
                "figure": record,
            }
        )
    return chunks


def _formula_chunks(records: list[dict[str, Any]]) -> list[dict[str, Any]]:
    chunks = []
    for index, record in enumerate(records, start=1):
        search_terms = record.get("search_terms", [])
        content = (
            f"{record['caption']}. {record['expression']}\n"
            f"Meaning: {record['meaning']}\n"
            f"Search terms: {', '.join(search_terms)}"
        )
        chunks.append(
            {
                "id": f"formula-{index}",
                "type": "formula",
                "label": "",
                "page": record["page"],
                "section": record["section"],
                "caption": record["caption"],
                "content": content,
                "search_terms": search_terms,
                "formula": record,
            }
        )
    return chunks


def build_corpus(pdf_path: Path | None = None) -> list[dict[str, Any]]:
    """Extract page text and add curated table, figure and formula records."""
    source = pdf_path or settings.book_path
    if not source.is_file():
        raise FileNotFoundError(
            f"Reference PDF not found at {source}. Copy Machine_Learning_Essentials.pdf "
            "into data/reference/ or set BOOK_PATH."
        )

    curated = load_curated()
    chunks = _text_chunks(source, curated["page_sections"])
    chunks.extend(_table_chunks(curated["tables"]))
    chunks.extend(_figure_chunks(curated["figures"]))
    chunks.extend(_formula_chunks(curated["formulas"]))
    return chunks
