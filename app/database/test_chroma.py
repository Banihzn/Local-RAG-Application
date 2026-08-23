from app.database.chroma import add_document, search_documents
from app.rag.embeddings import create_embedding


texts = [
    "RAG combines information retrieval with language generation.",
    "Embeddings convert text into numerical vectors.",
    "ChromaDB is a vector database used to store and search embeddings.",
]


for index, text in enumerate(texts):
    embedding = create_embedding(text)

    add_document(
        document_id=f"test-{index}",
        text=text,
        embedding=embedding,
    )


query = "What is RAG?"

query_embedding = create_embedding(query)

results = search_documents(
    query_embedding=query_embedding,
    n_results=2,
)


print("\nSearch results:")
print("=" * 60)

for document in results["documents"][0]:
    print(document)
    print("-" * 60)