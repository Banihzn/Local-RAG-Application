from openai import OpenAI


client = OpenAI(
    base_url="http://127.0.0.1:50210/v1",
    api_key="dummy"
)


def generate_answer(question: str, context: str) -> str:
    """
    Generates an answer using the local Foundry Local LLM.
    """

    prompt = f"""
You are a helpful RAG assistant.

Answer the user's question using ONLY the provided context.

If the answer cannot be found in the context, say:
"I don't have enough information in the provided documents."

Context:
--------------------
{context}
--------------------

Question:
{question}

Answer:
"""

    response = client.chat.completions.create(
        model="qwen3-4b",
        messages=[
            {
                "role": "user",
                "content": prompt,
            }
        ],
    )

    return response.choices[0].message.content


if __name__ == "__main__":
    context = """
    RAG combines information retrieval with language generation.
    A RAG system retrieves relevant information from documents
    and provides that information to a language model as context.
    """

    question = "What is RAG?"

    answer = generate_answer(
        question=question,
        context=context,
    )

    print("Answer:")
    print("=" * 60)
    print(answer)