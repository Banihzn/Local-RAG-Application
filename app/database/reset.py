import chromadb


client = chromadb.PersistentClient(
    path="data/chroma"
)

try:
    client.delete_collection("documents")
    print("Documents collection deleted successfully.")
except Exception:
    print("Documents collection did not exist.")

client.get_or_create_collection(
    name="documents"
)

print("Fresh documents collection created.")