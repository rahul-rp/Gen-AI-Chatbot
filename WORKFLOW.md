# AI Workflow

This document explains the two core AI pipelines in this application: **document indexing** and **chat/retrieval**.

---

## Overview

This application implements **RAG (Retrieval-Augmented Generation)** — a pattern where an LLM answers questions using context retrieved from a private knowledge base rather than relying solely on its training data.

```
┌─────────────────────────────────────────────────────────┐
│                    INDEXING PIPELINE                    │
│                                                         │
│  PDF Upload → Parse → Chunk → Embed → Vector Store      │
└─────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────┐
│                    CHAT PIPELINE                        │
│                                                         │
│  Question → Embed → Retrieve → Augment Prompt → Answer  │
└─────────────────────────────────────────────────────────┘
```

---

## Indexing Pipeline

Triggered when a PDF is uploaded via `POST /api/documents/upload`.

### Step 1 — Document Parsing

**Component:** `SimpleDirectoryReader` (LlamaIndex)

The PDF file is loaded and parsed into `Document` objects. Each `Document` holds the raw text extracted from the PDF along with metadata (filename, page number, etc.).

### Step 2 — Chunking

**Component:** LlamaIndex `NodeParser` (configured globally)

Long documents are split into smaller, overlapping **chunks** (called **nodes** in LlamaIndex). This is necessary because:

- LLMs have a limited context window — you cannot feed an entire document at once.
- Smaller chunks improve retrieval precision — the system can pinpoint the exact passage relevant to a question.

**Configuration:**

| Parameter | Value | Meaning |
|---|---|---|
| `CHUNK_SIZE` | `1024` tokens | Maximum tokens per chunk |
| `CHUNK_OVERLAP` | `200` tokens | Shared tokens between adjacent chunks |

The overlap ensures that sentences near chunk boundaries are not lost — they appear in both the preceding and following chunk.

### Step 3 — Embedding

**Component:** `OpenAIEmbedding` (`text-embedding-3-small`)

Each chunk is converted into a **vector embedding** — a fixed-length array of floating-point numbers that encodes the semantic meaning of the text. Semantically similar text produces vectors that are mathematically close to each other.

This step calls the OpenAI Embeddings API once per chunk.

### Step 4 — Vector Storage

**Component:** `ChromaVectorStore` + `VectorStoreIndex`

The chunk text and its embedding vector are stored together in **ChromaDB**, a persistent vector database. ChromaDB writes to disk (`./vector_store/`) so indexed documents survive server restarts.

`StorageContext` is the LlamaIndex abstraction that routes vector writes to the configured store (ChromaDB in this case).

```
PDF
 │
 ▼
Parsed Text
 │
 ▼
Chunks (nodes)  ← chunk_size=1024, chunk_overlap=200
 │
 ▼
Embeddings  ← OpenAI text-embedding-3-small
 │
 ▼
ChromaDB (vector_store/)
```

---

## Chat / Retrieval Pipeline

Triggered on every `POST /api/chat` request.

### Step 1 — Question Embedding

**Component:** `OpenAIEmbedding` (same model used during indexing)

The user's question is converted into an embedding vector using the same model that was used to embed the document chunks. This ensures the question and chunks exist in the same vector space.

### Step 2 — Similarity Search (Retrieval)

**Component:** `VectorStoreIndex.as_query_engine()`, ChromaDB ANN search

ChromaDB performs an **Approximate Nearest Neighbor (ANN)** search — it finds the `TOP_K` document chunks whose embedding vectors are closest to the question embedding, measured by **cosine similarity**.

These retrieved chunks represent the most semantically relevant passages from all indexed documents.

**Configuration:**

| Parameter | Value | Meaning |
|---|---|---|
| `TOP_K` | `5` | Number of chunks retrieved per query |

### Step 3 — Prompt Augmentation

**Component:** LlamaIndex `ResponseSynthesizer`

The retrieved chunks are inserted into a prompt template alongside the original question:

```
Context:
  [chunk 1 text]
  [chunk 2 text]
  ...
  [chunk N text]

Question: {user question}

Answer:
```

This is the **augmentation** step in RAG — the LLM is given factual context from the documents so its answer is grounded in the uploaded content rather than hallucinated.

### Step 4 — Answer Generation

**Component:** `OpenAI` LLM (`gpt-4.1`)

The augmented prompt is sent to the LLM, which synthesizes a coherent answer from the retrieved context. The response is returned to the user as a plain string.

```
User Question
 │
 ▼
Question Embedding  ← OpenAI text-embedding-3-small
 │
 ▼
ANN Search in ChromaDB  ← top_k=5
 │
 ▼
Top-K Relevant Chunks
 │
 ▼
Augmented Prompt  (context + question)
 │
 ▼
LLM (GPT-4.1)
 │
 ▼
Answer
```

---

## Key Components

| Component | Role |
|---|---|
| **LlamaIndex** | Orchestrates the full RAG pipeline — parsing, chunking, indexing, retrieval, and synthesis |
| **ChromaDB** | Persists vector embeddings on disk; handles fast ANN similarity search |
| **OpenAI Embeddings** | Converts text to semantic vectors (both at index time and query time) |
| **OpenAI LLM** | Synthesizes natural language answers from retrieved context |
| **StorageContext** | LlamaIndex abstraction that routes vector I/O to the configured store |
| **VectorStoreIndex** | LlamaIndex index type that stores and retrieves via vector similarity |
| **QueryEngine** | LlamaIndex pipeline combining retrieval + response synthesis |

---

## Why RAG?

Without RAG, an LLM can only answer from its training data (knowledge cutoff) and cannot access private documents. RAG closes this gap by:

1. Storing your documents as searchable embeddings.
2. Fetching only the relevant passages at query time.
3. Letting the LLM use those passages as authoritative context.

This means the model's answers are traceable to specific document content, reducing hallucination on domain-specific questions.