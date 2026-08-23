import re

from openai import OpenAI

from app.rag.embeddings import create_embedding
from app.database.chroma import search_documents


client = OpenAI(
    base_url="http://127.0.0.1:50210/v1",
    api_key="foundry-local",
)

MODEL_NAME = "qwen3-4b"

# Lower distance = more relevant
MAX_DISTANCE = 1.35

MAX_RESULTS = 5


# ============================================================
# CLEAN MODEL OUTPUT
# ============================================================

def clean_thinking(text: str) -> str:
    """
    Remove model reasoning from the final answer.
    """

    if not text:
        return ""

    text = str(text).strip()

    lower_text = text.lower()

    # --------------------------------------------------------
    # Remove <think>...</think>
    # --------------------------------------------------------

    start = lower_text.find("<think>")

    if start != -1:

        end = lower_text.find(
            "</think>",
            start,
        )

        if end != -1:

            text = (
                text[:start]
                + text[
                    end + len("</think>"):
                ]
            )

        else:

            text = text[:start]

    # --------------------------------------------------------
    # Remove <thinking>...</thinking>
    # --------------------------------------------------------

    lower_text = text.lower()

    start = lower_text.find(
        "<thinking>"
    )

    if start != -1:

        end = lower_text.find(
            "</thinking>",
            start,
        )

        if end != -1:

            text = (
                text[:start]
                + text[
                    end + len("</thinking>"):
                ]
            )

        else:

            text = text[:start]

    return text.strip()


# ============================================================
# PAGE LIMIT DETECTION
# ============================================================

def detect_page_limit(question: str):
    """
    Detect questions such as:

    first 10 pages
    first 5 pages
    first 3 pages
    """

    patterns = [
        r"first\s+(\d+)\s+pages?",
        r"first\s+(\d+)\s+page",
    ]

    question_lower = question.lower()

    for pattern in patterns:

        match = re.search(
            pattern,
            question_lower,
        )

        if match:

            return int(
                match.group(1)
            )

    return None


# ============================================================
# SEARCH
# ============================================================

def retrieve_documents(
    question: str,
    query_embedding,
    page_limit=None,
):
    """
    Retrieve relevant document chunks.
    """

    results = search_documents(
        query_embedding=query_embedding,
        n_results=MAX_RESULTS * 2,
    )

    documents = results.get(
        "documents",
        [[]],
    )[0]

    ids = results.get(
        "ids",
        [[]],
    )[0]

    metadatas = results.get(
        "metadatas",
        [[]],
    )[0]

    distances = results.get(
        "distances",
        [[]],
    )[0]

    candidates = []

    for (
        document_id,
        document,
        metadata,
        distance,
    ) in zip(
        ids,
        documents,
        metadatas,
        distances,
    ):

        metadata = metadata or {}

        page = metadata.get(
            "page"
        )

        filename = metadata.get(
            "filename",
            "Unknown document",
        )

        chunk_index = metadata.get(
            "chunk_index",
            0,
        )

        # ----------------------------------------------------
        # Page filter
        # ----------------------------------------------------

        if (
            page_limit is not None
            and page is not None
            and page > page_limit
        ):
            continue

        # ----------------------------------------------------
        # Similarity filter
        # ----------------------------------------------------

        if distance > MAX_DISTANCE:

            continue

        candidates.append(
            {
                "id": document_id,
                "filename": filename,
                "page": page,
                "chunk_index": chunk_index,
                "distance": distance,
                "text": document,
            }
        )

    # --------------------------------------------------------
    # Sort by relevance
    # --------------------------------------------------------

    candidates.sort(
        key=lambda item: item["distance"]
    )

    if not candidates:

        return []

    return candidates[:MAX_RESULTS]


# ============================================================
# BUILD CONTEXT
# ============================================================

def build_context(sources):

    context_parts = []

    for index, source in enumerate(
        sources,
        start=1,
    ):

        page_information = ""

        if source["page"] is not None:

            page_information = (
                f"Page: {source['page']}"
            )

        context_parts.append(
            f"""
SOURCE {index}

File: {source['filename']}
{page_information}
Chunk: {source['chunk_index']}

Content:
{source['text']}
"""
        )

    return "\n\n---\n\n".join(
        context_parts
    )


# ============================================================
# ASK RAG
# ============================================================

def ask_rag(question: str):

    # ========================================================
    # 1. CREATE EMBEDDING
    # ========================================================

    query_embedding = create_embedding(
        question
    )

    # ========================================================
    # 2. PAGE LIMIT
    # ========================================================

    page_limit = detect_page_limit(
        question
    )

    # ========================================================
    # 3. RETRIEVE
    # ========================================================

    sources = retrieve_documents(
        question=question,
        query_embedding=query_embedding,
        page_limit=page_limit,
    )

    # ========================================================
    # 4. NO RELEVANT INFORMATION
    # ========================================================

    if not sources:

        return (
            "The information is not available "
            "in the document.",
            [],
        )

    # ========================================================
    # 5. BUILD CONTEXT
    # ========================================================

    context = build_context(
        sources
    )

    # ========================================================
    # 6. SCOPE
    # ========================================================

    if page_limit is not None:

        scope = (
            f"The user asked about the first "
            f"{page_limit} pages. "
            f"You MUST use only information from "
            f"pages 1 through {page_limit}."
        )

    else:

        scope = (
            "Use the retrieved document context."
        )

    # ========================================================
    # 7. PROMPT
    # ========================================================

    prompt = f"""
You are a precise document question-answering assistant.

Your job is to answer the user's question using ONLY
the information contained in the provided document context.

{scope}

IMPORTANT RULES:

1. Never invent facts.

2. Never use outside knowledge to fill missing information.

3. If the answer cannot be determined from the context,
   clearly say that the information is not available.

4. Prefer direct answers over long explanations.

5. Do not mention the retrieval process.

6. Do not mention chunks, embeddings, vectors, or similarity.

7. Do not output your reasoning.

8. Never output <think>, </think>, <thinking>, or
   </thinking>.

9. Return ONLY the final answer.

10. Carefully distinguish terminology.

For example:

HTML = markup language
CSS = stylesheet language
JavaScript = programming language

Do not call HTML or CSS programming languages.

11. If the question asks for a list,
return a clear bullet list.

12. If the question asks "what programming languages",
only classify actual programming languages as programming
languages. You may mention HTML/CSS separately if relevant.

13. Use page information when the question specifies pages.

14. If the user's question is a casual greeting or small talk
and is not related to the document, do not force the document
context into the answer. Keep the response short.

DOCUMENT CONTEXT:

{context}

USER QUESTION:

{question}

FINAL ANSWER:
"""

    # ========================================================
    # 8. GENERATE
    # ========================================================

    response = client.chat.completions.create(
        model=MODEL_NAME,
        messages=[
            {
                "role": "user",
                "content": prompt,
            }
        ],
    )

    raw_answer = (
        response
        .choices[0]
        .message
        .content
    )

    # ========================================================
    # 9. CLEAN
    # ========================================================

    answer = clean_thinking(
        raw_answer
    )

    # ========================================================
    # 10. FALLBACK
    # ========================================================

    if not answer:

        answer = (
            "I don't have enough information "
            "in the provided documents."
        )

    # ========================================================
    # 11. RETURN
    # ========================================================

    return answer, sources


# ============================================================
# TEST
# ============================================================

if __name__ == "__main__":

    test_question = (
        "What programming languages are used "
        "in the first 10 pages of the PDF?"
    )

    answer, sources = ask_rag(
        test_question
    )

    print()
    print("=" * 60)
    print("ANSWER")
    print("=" * 60)
    print(answer)

    print()
    print("=" * 60)
    print("SOURCES")
    print("=" * 60)

    for source in sources:

        print(
            f"File: {source['filename']}"
        )

        print(
            f"Page: {source['page']}"
        )

        print(
            f"Chunk: {source['chunk_index']}"
        )

        print(
            f"Distance: {source['distance']}"
        )

        print(
            "-" * 60
        )