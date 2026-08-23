import chromadb


client = chromadb.PersistentClient(
    path="data/chroma"
)


COLLECTION_NAME = "documents"


def get_collection():
    """Return the current ChromaDB collection."""

    return client.get_or_create_collection(
        name=COLLECTION_NAME
    )


def add_document(
    document_id: str,
    text: str,
    embedding: list[float],
    metadata: dict | None = None,
):
    """Add one document chunk to ChromaDB."""

    collection = get_collection()

    collection.add(
        ids=[document_id],
        documents=[text],
        embeddings=[embedding],
        metadatas=[metadata] if metadata else None,
    )


def search_documents(
    query_embedding: list[float],
    n_results: int = 3,
):
    """Search for relevant document chunks and return distances."""

    collection = get_collection()

    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=n_results,
        include=[
            "documents",
            "metadatas",
            "distances",
        ],
    )

    return results


def document_exists(filename: str) -> bool:
    """Check whether a document already exists."""

    collection = get_collection()

    results = collection.get(
        where={
            "filename": filename
        },
        limit=1,
    )

    return len(results["ids"]) > 0


def list_documents():
    """Return all unique uploaded document names."""

    collection = get_collection()

    results = collection.get(
        include=["metadatas"]
    )

    documents = {}

    for metadata in results["metadatas"]:

        if not metadata:
            continue

        filename = metadata.get("filename")

        if filename:
            documents[filename] = documents.get(
                filename,
                0
            ) + 1

    return documents


def delete_document(filename: str):
    """Delete all chunks belonging to a document."""

    collection = get_collection()

    results = collection.get(
        where={
            "filename": filename
        }
    )

    ids = results["ids"]

    if ids:
        collection.delete(
            ids=ids
        )

    return len(ids)