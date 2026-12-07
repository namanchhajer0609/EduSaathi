
"""Split knowledge documents into smaller, context-preserving chunks."""

from __future__ import annotations

import re


DEFAULT_CHUNK_SIZE = 1000
DEFAULT_CHUNK_OVERLAP = 150


def _split_into_paragraphs(text: str) -> list[str]:
    return [
        paragraph.strip()
        for paragraph in re.split(r"\n\s*\n", text)
        if paragraph.strip()
    ]


def _split_long_paragraph(paragraph: str, chunk_size: int) -> list[str]:
    pieces = []
    remaining = paragraph.strip()

    while len(remaining) > chunk_size:
        split_at = remaining.rfind(" ", 0, chunk_size)

        if split_at <= 0:
            split_at = chunk_size

        pieces.append(remaining[:split_at].strip())
        remaining = remaining[split_at:].strip()

    if remaining:
        pieces.append(remaining)

    return pieces


def chunk_document(
    text: str,
    chunk_size: int = DEFAULT_CHUNK_SIZE,
    overlap: int = DEFAULT_CHUNK_OVERLAP,
) -> list[dict]:
    """Split a document into chunks while retaining section information."""

    if not isinstance(text, str):
        raise TypeError("Document text must be a string.")

    if chunk_size <= 0:
        raise ValueError("chunk_size must be greater than zero.")

    if overlap < 0 or overlap >= chunk_size:
        raise ValueError("overlap must be between 0 and chunk_size - 1.")

    text = text.replace("\r\n", "\n").replace("\r", "\n").strip()

    if not text:
        return []

    chunks = []
    current_parts = []
    current_length = 0
    current_section = "Introduction"

    def save_current_chunk():
        nonlocal current_parts, current_length

        if not current_parts:
            return

        content = "\n\n".join(current_parts).strip()

        if content:
            chunks.append(
                {
                    "content": content,
                    "chunk_index": len(chunks),
                    "section": current_section,
                }
            )

        current_parts = []
        current_length = 0

    for paragraph in _split_into_paragraphs(text):
        heading_match = re.match(r"^#{1,6}\s+(.+)$", paragraph)

        # Save the previous section before switching to a new heading.
        if heading_match:
            save_current_chunk()
            current_section = heading_match.group(1).strip()

        if len(paragraph) > chunk_size:
            save_current_chunk()

            for part in _split_long_paragraph(paragraph, chunk_size):
                chunks.append(
                    {
                        "content": part,
                        "chunk_index": len(chunks),
                        "section": current_section,
                    }
                )

            continue

        additional_length = len(paragraph) + (2 if current_parts else 0)

        if current_length + additional_length > chunk_size:
            previous_content = "\n\n".join(current_parts)
            save_current_chunk()

            if overlap > 0 and previous_content:
                overlap_text = previous_content[-overlap:].strip()

                if overlap_text:
                    current_parts = [overlap_text]
                    current_length = len(overlap_text)

        current_parts.append(paragraph)
        current_length += len(paragraph)

        if len(current_parts) > 1:
            current_length += 2

    save_current_chunk()

    return chunks
