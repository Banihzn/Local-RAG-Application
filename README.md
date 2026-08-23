# Local RAG Application

A fully local **Retrieval-Augmented Generation (RAG)** application for asking questions about personal documents using semantic search, vector retrieval, and locally running language models.

The system processes PDF and DOCX documents, splits them into meaningful chunks, generates vector embeddings, stores them in ChromaDB, retrieves the most relevant document sections, and generates grounded answers using a locally hosted Qwen model.

> **No cloud LLM API is required for inference.** Documents, embeddings, retrieval, and generation can run locally.

---

## ✨ Features

* 📄 **PDF & DOCX document support**
* ✂️ **Overlapping text chunking**
* 🧠 **Local embedding generation**
* 🔎 **Semantic vector search**
* 🗄️ **ChromaDB vector database**
* 🤖 **Local Qwen 3 LLM inference**
* 📚 **Source-aware answers**
* 📑 **Page-level source tracking**
* 🎯 **Retrieval distance filtering**
* 🔢 **Page-based question filtering**
* 🛡️ **Grounded answers with hallucination prevention**
* 🚫 **Safe fallback when information is unavailable**
* 🖥️ **Interactive Streamlit interface**
* 🔐 **Local/private document processing**

---

## 🏗️ Architecture

```text
                    ┌─────────────────────┐
                    │      User Query     │
                    └──────────┬──────────┘
                               │
                               ▼
                    ┌─────────────────────┐
                    │ Query Embedding     │
                    │   Qwen Embedding    │
                    └──────────┬──────────┘
                               │
                               ▼
                    ┌─────────────────────┐
                    │     ChromaDB        │
                    │  Semantic Search    │
                    └──────────┬──────────┘
                               │
                         Top-K Results
                               │
                               ▼
                    ┌─────────────────────┐
                    │ Retrieval Filtering │
                    │ Distance + Pages    │
                    └──────────┬──────────┘
                               │
                               ▼
                    ┌─────────────────────┐
                    │  Context Builder    │
                    └──────────┬──────────┘
                               │
                               ▼
                    ┌─────────────────────┐
                    │    Qwen 3 4B LLM    │
                    │   Local Generation  │
                    └──────────┬──────────┘
                               │
                               ▼
                    ┌─────────────────────┐
                    │ Answer + Sources    │
                    └─────────────────────┘
```

---

## 🔄 Document Ingestion Pipeline

When a document is added to the system:

```text
Document
   │
   ▼
Document Loader
   │
   ▼
Page Extraction
   │
   ▼
Text Chunking
   │
   ▼
Embedding Generation
   │
   ▼
ChromaDB
   │
   ▼
Vector Store
```

Each chunk keeps metadata such as:

```text
filename
page
chunk_index
```

This allows retrieved information to be traced back to its original document and page.

---

## 🧠 Retrieval Pipeline

For every user question:

```text
Question
   │
   ▼
Embedding
   │
   ▼
Vector Similarity Search
   │
   ▼
Distance Filtering
   │
   ▼
Top Relevant Chunks
   │
   ▼
Context Construction
   │
   ▼
LLM
   │
   ▼
Grounded Answer
```

The system does not simply send the entire document to the language model.

Instead, it retrieves only the most relevant sections and uses those sections as the model's context.

---

## 🎯 Retrieval Quality

The retrieval layer uses a similarity-distance threshold to prevent weak matches from being passed to the language model.

```python
MAX_DISTANCE = 1.35
MAX_RESULTS = 5
```

Lower distance values represent more relevant matches.

The system:

1. Generates an embedding for the question.
2. Searches ChromaDB.
3. Retrieves candidate chunks.
4. Applies page filters when requested.
5. Removes low-relevance results.
6. Sorts remaining chunks by relevance.
7. Passes the best results to the LLM.

If no sufficiently relevant information is found, the system returns a safe fallback instead of inventing an answer.

---

## 📑 Page-Aware Retrieval

The system can understand questions such as:

```text
What programming languages are mentioned in the first 10 pages?
```

The pipeline detects the requested page range and restricts retrieval accordingly.

Example:

```text
first 5 pages
first 10 pages
first 20 pages
```

This helps prevent information from later pages from influencing the answer.

---

## 🛡️ Grounded Generation

The LLM is explicitly instructed to:

* Use only retrieved document context.
* Never invent information.
* Never use external knowledge to fill missing information.
* Clearly state when information is unavailable.
* Avoid exposing internal retrieval details.
* Distinguish programming languages from markup and styling technologies.
* Return concise answers.
* Provide lists when the question asks for a list.

For example:

```text
HTML → Markup language
CSS → Stylesheet language
JavaScript → Programming language
```

This reduces common classification and hallucination errors.

---

## 🖥️ User Interface

The application uses **Streamlit** to provide an interactive interface for:

* Uploading documents
* Asking questions
* Viewing generated answers
* Inspecting retrieved sources
* Viewing document/page information

Example workflow:

```text
Upload Document
       ↓
Process Document
       ↓
Ask Question
       ↓
Retrieve Relevant Sources
       ↓
Generate Answer
       ↓
Display Sources
```

---

## 🗂️ Project Structure

```text
local-rag/
│
├── app/
│   ├── api/
│   │   └── __init__.py
│   │
│   ├── database/
│   │   ├── chroma.py
│   │   ├── inspect.py
│   │   ├── reset.py
│   │   └── test_chroma.py
│   │
│   ├── rag/
│   │   ├── chunker.py
│   │   ├── chunking.py
│   │   ├── embeddings.py
│   │   ├── generator.py
│   │   ├── ingestion.py
│   │   ├── loader.py
│   │   └── pipeline.py
│   │
│   ├── config.py
│   ├── main.py
│   ├── ui.py
│   └── __init__.py
│
├── requirements.txt
├── .gitignore
└── README.md
```

---

## ⚙️ Technology Stack

| Technology           | Purpose                                     |
| -------------------- | ------------------------------------------- |
| Python               | Core application                            |
| Streamlit            | Web interface                               |
| ChromaDB             | Vector database                             |
| OpenAI Python SDK    | Local OpenAI-compatible model communication |
| Qwen3-Embedding-0.6B | Text embeddings                             |
| Qwen3-4B             | Local answer generation                     |
| PyMuPDF              | PDF processing                              |
| python-docx          | DOCX processing                             |

---

## 🚀 Installation

### 1. Clone the repository

```bash
git clone https://github.com/Banihzn/Local-RAG-Application.git
cd Local-RAG-Application
```

### 2. Create a virtual environment

Windows:

```powershell
python -m venv .venv
.venv\Scripts\activate
```

Linux/macOS:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

---

## 🤖 Local Model Requirements

This project is designed to work with **Microsoft Foundry Local** and OpenAI-compatible local endpoints.

Required models:

```text
qwen3-4b
qwen3-embedding-0.6b
```

The local Foundry server should expose an OpenAI-compatible endpoint such as:

```text
http://127.0.0.1:50210/v1
```

Before running the application, make sure the required models are downloaded and loaded.

Example:

```powershell
foundry model load qwen3-embedding-0.6b-cuda-gpu
foundry model load qwen3-4b-cuda-gpu
```

Check available models:

```powershell
curl.exe http://127.0.0.1:50210/v1/models
```

---

## ▶️ Running the Application

Start the Streamlit interface:

```powershell
python -m streamlit run app\ui.py
```

The application will open in your browser.

---

## 🧪 Example Questions

After adding a document, you can ask questions such as:

```text
What programming language is mentioned in the document?
```

```text
What files are required for the assignment?
```

```text
What is discussed in the first 5 pages?
```

```text
What technologies are mentioned in the document?
```

If the requested information cannot be found in the retrieved context, the system responds with a safe fallback instead of generating unsupported information.

---

## 🔒 Privacy

The main goal of this project is to demonstrate a **local RAG architecture**.

Documents are processed locally and are not intentionally sent to external cloud LLM providers for inference.

The architecture is therefore suitable for experimenting with private documents and offline/local AI workflows.

> Note: Local model serving still depends on the configured local inference runtime and its environment.

---

## 🧩 Core Components

### Document Loader

Responsible for extracting text from supported document formats while preserving page boundaries.

### Chunking

Splits extracted text into smaller overlapping pieces.

Default configuration:

```text
Chunk size: 500 characters
Overlap: 100 characters
```

### Embeddings

Transforms document chunks and user questions into vector representations using:

```text
Qwen3-Embedding-0.6B
```

### Vector Database

ChromaDB stores:

```text
Document text
Embeddings
Document IDs
Metadata
```

### Retrieval

Retrieves the most relevant chunks using vector similarity.

### Generation

The retrieved context is passed to:

```text
Qwen3-4B
```

which generates the final grounded answer.

---

## 📌 Design Principles

This project follows several important RAG engineering principles:

* **Retrieval before generation**
* **Grounded generation**
* **Metadata-aware retrieval**
* **Page-level traceability**
* **Similarity-based filtering**
* **Explicit fallback behavior**
* **Local model inference**
* **Modular architecture**

The goal is not simply to build a chatbot, but to demonstrate the complete flow of a practical RAG system.

---

## 🔮 Future Improvements

Possible future extensions include:

* Hybrid keyword + semantic search
* Cross-encoder reranking
* Better document-aware chunking
* Streaming LLM responses
* Conversation memory
* Multi-document filtering
* Citation highlighting
* Retrieval evaluation metrics
* Automated RAG benchmark datasets
* Docker deployment
* REST API
* Authentication
* Production deployment

---

## 📄 License

This project is currently provided for educational and portfolio purposes.

A formal open-source license can be added later if required.

---

## 👨‍💻 Author

**Bani Haznevi**

Artificial Intelligence Engineering Student

GitHub: [@Banihzn](https://github.com/Banihzn)

---

## ⭐ Project Goal

This project was developed to understand and implement the complete architecture of a local Retrieval-Augmented Generation system, from document ingestion and vectorization to semantic retrieval and grounded LLM generation.

**Built with Python · ChromaDB · Qwen · Streamlit**
