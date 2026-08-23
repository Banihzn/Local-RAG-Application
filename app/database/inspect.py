import chromadb


client = chromadb.PersistentClient(
    path="data/chroma"
)

collection = client.get_or_create_collection(
    name="documents"
)

data = collection.get(
    include=["documents"]
)

print(f"Total chunks: {len(data['ids'])}")
print("=" * 60)

for document_id, document in zip(data["ids"], data["documents"]):
    print(f"ID: {document_id}")
    print(f"TEXT: {document[:200]}")
    print("-" * 60)