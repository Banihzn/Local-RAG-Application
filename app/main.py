from openai import OpenAI

client = OpenAI(
    base_url="http://127.0.0.1:50210/v1",
    api_key="dummy"
)

response = client.chat.completions.create(
    model="qwen3-4b",
    messages=[
        {
            "role": "user",
            "content": "Explain what RAG is in one simple sentence."
        }
    ]
)

print(response.choices[0].message.content)