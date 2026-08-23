def chunk_text(
    text: str,
    chunk_size: int = 500,
    chunk_overlap: int = 100,
) -> list[str]:
    """
    Split text into overlapping chunks.
    """

    if not text or not text.strip():
        return []

    text = text.strip()

    if chunk_size <= 0:
        raise ValueError(
            "chunk_size must be greater than 0."
        )

    if chunk_overlap < 0:
        raise ValueError(
            "chunk_overlap cannot be negative."
        )

    if chunk_overlap >= chunk_size:
        raise ValueError(
            "chunk_overlap must be smaller than chunk_size."
        )

    chunks = []

    start = 0
    text_length = len(text)

    while start < text_length:

        end = start + chunk_size

        chunk = text[start:end].strip()

        if chunk:
            chunks.append(chunk)

        if end >= text_length:
            break

        start = end - chunk_overlap

    return chunks


if __name__ == "__main__":

    sample_text = (
        "This is a test document. "
        "The chunking system splits long documents "
        "into smaller overlapping pieces."
    )

    chunks = chunk_text(
        sample_text,
        chunk_size=50,
        chunk_overlap=10,
    )

    print(
        f"Created {len(chunks)} chunks."
    )

    for index, chunk in enumerate(
        chunks,
        start=1,
    ):

        print(
            f"\nChunk {index}:"
        )

        print(chunk)