from pathlib import Path
import hashlib

from app.rag.loader import load_document
from app.rag.chunking import chunk_text
from app.rag.embeddings import create_embedding
from app.database.chroma import (
    add_document,
    document_exists,
)


def ingest_document(file_path: str) -> int:
    """
    Load a document page-by-page, create chunks,
    generate embeddings, and store them in ChromaDB.

    Each chunk keeps its original page number.
    """

    path = Path(file_path)

    # ========================================================
    # 1. Check duplicate document
    # ========================================================

    if document_exists(path.name):

        raise ValueError(
            f"Document '{path.name}' already exists."
        )

    # ========================================================
    # 2. Load document
    # ========================================================

    pages = load_document(
        str(path)
    )

    if not pages:

        raise ValueError(
            "The document is empty or could not be read."
        )

    # ========================================================
    # 3. Process every page
    # ========================================================

    total_chunks = 0

    for page_number, page_text in enumerate(
        pages,
        start=1,
    ):

        if not page_text.strip():

            continue

        # ----------------------------------------------------
        # Split current page into chunks
        # ----------------------------------------------------

        chunks = chunk_text(
            page_text
        )

        # ----------------------------------------------------
        # Process chunks
        # ----------------------------------------------------

        for chunk_index, chunk in enumerate(
            chunks
        ):

            if not chunk.strip():

                continue

            # ------------------------------------------------
            # Unique chunk ID
            # ------------------------------------------------

            raw_id = (
                f"{path.name}:"
                f"page-{page_number}:"
                f"chunk-{chunk_index}"
            )

            document_id = hashlib.md5(
                raw_id.encode("utf-8")
            ).hexdigest()

            # ------------------------------------------------
            # Create embedding
            # ------------------------------------------------

            embedding = create_embedding(
                chunk
            )

            # ------------------------------------------------
            # Metadata
            # ------------------------------------------------

            metadata = {
                "filename": path.name,
                "page": page_number,
                "chunk_index": chunk_index,
            }

            # ------------------------------------------------
            # Store chunk
            # ------------------------------------------------

            add_document(
                document_id=document_id,
                text=chunk,
                embedding=embedding,
                metadata=metadata,
            )

            total_chunks += 1

    # ========================================================
    # 4. Return chunk count
    # ========================================================

    return total_chunks


if __name__ == "__main__":

    test_file = (
        "data/documents/BaniHAZNEVI_CV.pdf"
    )

    try:

        count = ingest_document(
            test_file
        )

        print(
            f"Ingestion successful: "
            f"{count} chunks created."
        )

    except ValueError as error:

        print(
            f"Ingestion failed: {error}"
        )