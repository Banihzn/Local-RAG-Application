from openai import OpenAI


client = OpenAI(
    base_url="http://127.0.0.1:50210/v1",
    api_key="dummy"
)


def create_embedding(text: str) -> list[float]:
    """
    Converts text into a numerical embedding vector
    using the local Foundry Local embedding model.
    """

    response = client.embeddings.create(
        model="qwen3-embedding-0.6b",
        input=text
    )

    return response.data[0].embedding


if __name__ == "__main__":
    text = "Retrieval-Augmented Generation combines retrieval with generation."

    embedding = create_embedding(text)

    print("Embedding created successfully!")
    print(f"Vector dimensions: {len(embedding)}")
    print(f"First 10 values: {embedding[:10]}")