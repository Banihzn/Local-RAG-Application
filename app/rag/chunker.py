def chunk_text(
    text: str,
    chunk_size: int = 500,
    chunk_overlap: int = 50
) -> list[str]:
    """
    Splits text into overlapping chunks.

    Args:
        text: Source document text.
        chunk_size: Maximum number of characters per chunk.
        chunk_overlap: Number of overlapping characters.

    Returns:
        A list of text chunks.
    """

    if not text.strip():
        return []

    if chunk_overlap >= chunk_size:
        raise ValueError("chunk_overlap must be smaller than chunk_size")

    chunks = []

    start = 0
    text_length = len(text)

    while start < text_length:
        end = start + chunk_size
        chunk = text[start:end].strip()

        if chunk:
            chunks.append(chunk)

        start += chunk_size - chunk_overlap

    return chunks


if __name__ == "__main__":
    from loader import load_text_file

    document = load_text_file("data/documents/rag_test.txt")

    chunks = chunk_text(document)

    print(f"Document split into {len(chunks)} chunks.")
    print("=" * 60)

    for index, chunk in enumerate(chunks, start=1):
        print(f"\nCHUNK {index}")
        print("-" * 60)
        print(chunk)