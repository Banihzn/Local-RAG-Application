import os

import streamlit as st

from app.rag.pipeline import ask_rag
from app.rag.ingestion import ingest_document

from app.database.chroma import (
    list_documents,
    delete_document,
)


# ============================================================
# PAGE CONFIG
# ============================================================

st.set_page_config(
    page_title="Local RAG Assistant",
    page_icon="🤖",
    layout="centered",
)


# ============================================================
# SESSION STATE
# ============================================================

if "messages" not in st.session_state:
    st.session_state.messages = []


# ============================================================
# HEADER
# ============================================================

st.title("🤖 Local RAG Assistant")

st.caption(
    "Ask questions about your uploaded documents."
)


# ============================================================
# SIDEBAR
# ============================================================

with st.sidebar:

    st.header("📄 Documents")

    uploaded_file = st.file_uploader(
        "Upload a document",
        type=[
            "pdf",
            "docx",
            "txt",
            "md",
        ],
    )

    if uploaded_file is not None:

        st.write(
            f"Selected: **{uploaded_file.name}**"
        )

        if st.button(
            "📥 Add Document",
            use_container_width=True,
        ):

            documents_dir = "data/documents"

            os.makedirs(
                documents_dir,
                exist_ok=True,
            )

            file_path = os.path.join(
                documents_dir,
                uploaded_file.name,
            )

            with open(
                file_path,
                "wb",
            ) as file:

                file.write(
                    uploaded_file.getbuffer()
                )

            try:

                with st.spinner(
                    "Processing document..."
                ):

                    chunk_count = ingest_document(
                        file_path
                    )

                st.success(
                    f"Document added successfully! "
                    f"{chunk_count} chunks created."
                )

                st.rerun()

            except ValueError as error:

                st.warning(
                    f"⚠️ {error}"
                )

            except Exception as error:

                st.error(
                    "An unexpected error occurred."
                )

                st.exception(error)

    # ========================================================
    # DOCUMENT LIST
    # ========================================================

    st.divider()

    st.header("📚 Uploaded Documents")

    documents = list_documents()

    if not documents:

        st.info(
            "No documents uploaded yet."
        )

    else:

        for filename, chunk_count in documents.items():

            st.markdown(
                f"**📄 {filename}**"
            )

            st.caption(
                f"{chunk_count} chunks"
            )

            if st.button(
                f"🗑️ Delete {filename}",
                key=f"delete_{filename}",
                use_container_width=True,
            ):

                try:

                    deleted_count = delete_document(
                        filename
                    )

                    st.success(
                        f"Deleted {deleted_count} chunks."
                    )

                    st.rerun()

                except Exception as error:

                    st.error(
                        "Could not delete document."
                    )

                    st.exception(error)

    # ========================================================
    # CHAT CONTROLS
    # ========================================================

    st.divider()

    st.header("⚙️ Chat")

    if st.button(
        "🧹 Clear Chat",
        use_container_width=True,
    ):

        st.session_state.messages = []

        st.rerun()


# ============================================================
# CHAT HISTORY
# ============================================================

for message in st.session_state.messages:

    with st.chat_message(
        message["role"]
    ):

        st.markdown(
            message["content"]
        )

        # ----------------------------------------------------
        # SOURCES
        # ----------------------------------------------------

        if (
            message["role"] == "assistant"
            and message.get("sources")
        ):

            sources = message["sources"]

            with st.expander(
                f"📚 Sources ({len(sources)})"
            ):

                for index, source in enumerate(
                    sources,
                    start=1,
                ):

                    st.markdown(
                        f"### Source {index}"
                    )

                    st.write(
                        f"📄 **File:** "
                        f"{source.get('filename', 'Unknown')}"
                    )

                    page = source.get(
                        "page"
                    )

                    if page is not None:

                        st.write(
                            f"📑 **Page:** {page}"
                        )

                    st.write(
                        f"🧩 **Chunk:** "
                        f"{source.get('chunk_index', 0)}"
                    )

                    distance = source.get(
                        "distance"
                    )

                    if distance is not None:

                        st.write(
                            f"🔍 **Retrieval distance:** "
                            f"{distance:.4f}"
                        )

                    st.write(
                        source.get(
                            "text",
                            "",
                        )
                    )

                    if index < len(sources):

                        st.divider()


# ============================================================
# CHAT INPUT
# ============================================================

question = st.chat_input(
    "Ask something about your documents..."
)


# ============================================================
# PROCESS QUESTION
# ============================================================

if question:

    # --------------------------------------------------------
    # USER MESSAGE
    # --------------------------------------------------------

    st.session_state.messages.append(
        {
            "role": "user",
            "content": question,
        }
    )

    with st.chat_message(
        "user"
    ):

        st.markdown(
            question
        )

    # --------------------------------------------------------
    # ASSISTANT MESSAGE
    # --------------------------------------------------------

    with st.chat_message(
        "assistant"
    ):

        with st.spinner(
            "Searching documents..."
        ):

            try:

                answer, sources = ask_rag(
                    question
                )

                # --------------------------------------------
                # ANSWER
                # --------------------------------------------

                st.markdown(
                    answer
                )

                # --------------------------------------------
                # COPY ANSWER BUTTON
                # --------------------------------------------

                st.components.v1.html(
                    f"""
                    <script>
                    function copyAnswer() {{

                        navigator.clipboard.writeText(
                            {answer!r}
                        );

                        document.getElementById(
                            "copy-button"
                        ).innerText = "✅ Copied!";
                    }}
                    </script>

                    <button
                        id="copy-button"
                        onclick="copyAnswer()"
                        style="
                            padding: 8px 14px;
                            border-radius: 6px;
                            border: 1px solid #888;
                            background: #ffffff;
                            color: #000000;
                            cursor: pointer;
                            font-size: 14px;
                            font-weight: 600;
                        "
                    >
                        📋 Copy Answer
                    </button>
                    """,
                    height=50,
                )

                # --------------------------------------------
                # SOURCES
                # --------------------------------------------

                if sources:

                    with st.expander(
                        f"📚 Sources ({len(sources)})"
                    ):

                        for index, source in enumerate(
                            sources,
                            start=1,
                        ):

                            st.markdown(
                                f"### Source {index}"
                            )

                            st.write(
                                f"📄 **File:** "
                                f"{source.get('filename', 'Unknown')}"
                            )

                            page = source.get(
                                "page"
                            )

                            if page is not None:

                                st.write(
                                    f"📑 **Page:** {page}"
                                )

                            st.write(
                                f"🧩 **Chunk:** "
                                f"{source.get('chunk_index', 0)}"
                            )

                            distance = source.get(
                                "distance"
                            )

                            if distance is not None:

                                st.write(
                                    f"🔍 **Retrieval distance:** "
                                    f"{distance:.4f}"
                                )

                            st.write(
                                source.get(
                                    "text",
                                    "",
                                )
                            )

                            if index < len(sources):

                                st.divider()

                else:

                    st.info(
                        "No relevant sources were found."
                    )

            except Exception as error:

                answer = (
                    "I encountered an error "
                    "while processing your question."
                )

                sources = []

                st.error(
                    "RAG pipeline error."
                )

                st.exception(
                    error
                )

    # --------------------------------------------------------
    # SAVE ASSISTANT MESSAGE
    # --------------------------------------------------------

    st.session_state.messages.append(
        {
            "role": "assistant",
            "content": answer,
            "sources": sources,
        }
    )