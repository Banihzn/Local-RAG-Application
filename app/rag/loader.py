from pathlib import Path

import fitz
from docx import Document


SUPPORTED_EXTENSIONS = {
    ".txt",
    ".md",
    ".pdf",
    ".docx",
}


def load_text_file(file_path: str) -> list[str]:
    """Load a plain text or Markdown file as a single page."""

    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(
            f"File not found: {file_path}"
        )

    text = path.read_text(
        encoding="utf-8"
    )

    if text.strip():
        return [text]

    return []


def load_pdf_file(file_path: str) -> list[str]:
    """
    Extract text from a PDF while preserving page boundaries.

    Each list item represents one PDF page.
    """

    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(
            f"File not found: {file_path}"
        )

    document = fitz.open(path)

    pages = []

    for page in document:

        text = page.get_text()

        if text.strip():

            pages.append(
                text
            )

    document.close()

    return pages


def load_docx_file(file_path: str) -> list[str]:
    """Extract DOCX text as a single logical page."""

    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(
            f"File not found: {file_path}"
        )

    document = Document(path)

    paragraphs = [
        paragraph.text
        for paragraph in document.paragraphs
        if paragraph.text.strip()
    ]

    text = "\n\n".join(
        paragraphs
    )

    if text.strip():
        return [text]

    return []


def load_document(file_path: str) -> list[str]:
    """
    Load a supported document.

    Returns:
        list[str]:
        Each item represents a page or logical document section.
    """

    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(
            f"File not found: {file_path}"
        )

    extension = path.suffix.lower()

    if extension not in SUPPORTED_EXTENSIONS:

        raise ValueError(
            f"Unsupported file type: {extension}. "
            f"Supported types: "
            f"{', '.join(SUPPORTED_EXTENSIONS)}"
        )

    if extension in {".txt", ".md"}:

        return load_text_file(
            file_path
        )

    if extension == ".pdf":

        return load_pdf_file(
            file_path
        )

    if extension == ".docx":

        return load_docx_file(
            file_path
        )

    raise ValueError(
        f"Unsupported file type: {extension}"
    )


if __name__ == "__main__":

    file_path = (
        "data/documents/BaniHAZNEVI_CV.pdf"
    )

    pages = load_document(
        file_path
    )

    print(
        "Document loaded successfully!"
    )

    print(
        f"Total pages: {len(pages)}"
    )

    print(
        "-" * 60
    )

    for page_number, page_text in enumerate(
        pages,
        start=1,
    ):

        print(
            f"\nPAGE {page_number}"
        )

        print(
            "-" * 60
        )

        print(
            page_text[:500]
        )