
"""Load knowledge files and prepare them for vector database storage."""

from __future__ import annotations

import hashlib
import re
from pathlib import Path

from edusaathi_agent.config.settings import KNOWLEDGE_PATH
from edusaathi_agent.rag.chunking import chunk_document


SUPPORTED_EXTENSIONS = {".md", ".txt"}

KNOWLEDGE_CATEGORIES = {
    "careers",
    "courses",
    "skills",
    "education",
}


def _create_id(value: str) -> str:
    """Create a repeatable ID from a string."""
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def _extract_title(text: str, file_path: Path) -> str:
    """Use the first Markdown H1 as the title, or the filename."""
    for line in text.splitlines():
        match = re.match(r"^#\s+(.+)$", line.strip())

        if match:
            return match.group(1).strip()

    return file_path.stem.replace("_", " ").replace("-", " ").title()


def _get_category(file_path: Path, knowledge_root: Path) -> str:
    """Get the category from the document's parent folder."""
    try:
        relative_path = file_path.relative_to(knowledge_root)
    except ValueError:
        return "general"

    if relative_path.parts:
        folder_name = relative_path.parts[0].lower()

        if folder_name in KNOWLEDGE_CATEGORIES:
            return folder_name

    return "general"


def load_knowledge_documents(
    knowledge_root: Path | str = KNOWLEDGE_PATH,
) -> list[dict]:
    """
    Read all supported knowledge documents.

    Returns one dictionary per document, including its text and metadata.
    """
    root = Path(knowledge_root).expanduser().resolve()

    if not root.exists():
        raise FileNotFoundError(
            f"Knowledge directory does not exist: {root}"
        )

    if not root.is_dir():
        raise NotADirectoryError(
            f"Knowledge path is not a directory: {root}"
        )

    documents = []

    for file_path in sorted(root.rglob("*")):
        if not file_path.is_file():
            continue

        if file_path.suffix.lower() not in SUPPORTED_EXTENSIONS:
            continue

        try:
            text = file_path.read_text(encoding="utf-8").strip()
        except UnicodeDecodeError as error:
            raise ValueError(
                f"Could not read {file_path} as UTF-8."
            ) from error

        if not text:
            continue

        relative_path = file_path.relative_to(root).as_posix()
        document_id = _create_id(relative_path)

        documents.append(
            {
                "document_id": document_id,
                "title": _extract_title(text, file_path),
                "category": _get_category(file_path, root),
                "source_path": relative_path,
                "content": text,
            }
        )

    return documents


def prepare_knowledge_chunks(
    knowledge_root: Path | str = KNOWLEDGE_PATH,
    chunk_size: int = 1000,
    overlap: int = 150,
) -> list[dict]:
    """
    Load documents, split them into chunks, and attach source metadata.

    The returned records are ready to be inserted into ChromaDB.
    """
    documents = load_knowledge_documents(knowledge_root)

    prepared_chunks = []

    for document in documents:
        chunks = chunk_document(
            text=document["content"],
            chunk_size=chunk_size,
            overlap=overlap,
        )

        for chunk in chunks:
            chunk_id_source = (
                f'{document["document_id"]}:{chunk["chunk_index"]}'
            )

            prepared_chunks.append(
                {
                    "chunk_id": _create_id(chunk_id_source),
                    "document_id": document["document_id"],
                    "chunk_index": chunk["chunk_index"],
                    "content": chunk["content"],
                    "title": document["title"],
                    "category": document["category"],
                    "section": chunk["section"],
                    "source_path": document["source_path"],
                }
            )

    return prepared_chunks
