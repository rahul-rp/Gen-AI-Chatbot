# Gen AI Chatbot

A RAG (Retrieval-Augmented Generation) chatbot that answers questions from uploaded PDF documents. Built with FastAPI, LlamaIndex, and ChromaDB.

![UI Preview](docs/screenshots/home.png)

## Features

- Web UI for uploading PDFs and chatting (drag & drop supported)
- Ask questions and get answers grounded in your uploaded documents
- Persistent vector store — indexed documents survive server restarts
- REST API for programmatic access
- Configurable chunking, embedding model, and LLM via environment variables

## Tech Stack

| Layer | Technology |
|---|---|
| Web framework | FastAPI |
| Templating | Jinja2 |
| RAG framework | LlamaIndex |
| Vector database | ChromaDB (persistent, on-disk) |
| LLM | OpenAI GPT-4.1 |
| Embeddings | OpenAI text-embedding-3-small |

## Prerequisites

- Python 3.12+
- OpenAI API key

## Setup

**1. Clone the repository**

```bash
git clone https://github.com/rahul-rp/Gen-AI-Chatbot.git
cd gen-ai-chatbot
```

**2. Create a virtual environment**

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
```

**3. Install dependencies**

```bash
pip install -r requirements.txt
```

**4. Configure environment**

```bash
cp .env.example .env
```

Edit `.env` and fill in the required values:

```
OPENAI_API_KEY=sk-...       # Required
CHAT_MODEL=gpt-4.1          # LLM for answer generation
EMBEDDING_MODEL=text-embedding-3-small
CHUNK_SIZE=1024
CHUNK_OVERLAP=200
TOP_K=5
```

**5. Run the server**

```bash
uvicorn app.main:app --reload
```

| URL | Purpose |
|---|---|
| `http://localhost:8000` | Web UI (chat + PDF upload) |
| `http://localhost:8000/docs` | Interactive API docs (Swagger) |

## API Reference

### Upload a PDF

```
POST /api/documents/upload
Content-Type: multipart/form-data

file: <your-pdf-file>
```

**Response**
```json
{
  "filename": "document.pdf",
  "message": "PDF uploaded successfully."
}
```

### Ask a Question

```
POST /api/chat
Content-Type: application/json

{
  "question": "What are the key skills listed in the document?"
}
```

**Response**
```json
{
  "answer": "The key skills listed are..."
}
```

## Configuration Reference

| Variable | Default | Description |
|---|---|---|
| `OPENAI_API_KEY` | — | OpenAI API key (required) |
| `CHAT_MODEL` | `gpt-4.1` | LLM used for answer generation |
| `EMBEDDING_MODEL` | `text-embedding-3-small` | Model used to embed text chunks |
| `CHUNK_SIZE` | `1024` | Tokens per chunk when splitting documents |
| `CHUNK_OVERLAP` | `200` | Overlapping tokens between adjacent chunks |
| `TOP_K` | `5` | Number of chunks retrieved per query |
| `CHROMA_DB_PATH` | `./vector_store` | Directory where ChromaDB persists data |
| `CHROMA_COLLECTION` | `documents` | ChromaDB collection name |
| `PDF_UPLOAD_PATH` | `./documents/uploaded` | Directory where uploaded PDFs are saved |

## Project Structure

```
gen-ai-chatbot/
├── app/
│   ├── main.py               # FastAPI app entry point
│   ├── api/
│   │   ├── routes.py         # Router aggregation
│   │   ├── home.py           # Web UI route
│   │   ├── chat.py           # Chat endpoint
│   │   └── document.py       # Document upload endpoint
│   ├── core/
│   │   ├── config.py         # Environment-based settings
│   │   └── llama_config.py   # LlamaIndex global initialization
│   ├── schemas/
│   │   ├── chat.py           # Request/response models for chat
│   │   └── document.py       # Request/response models for documents
│   ├── services/
│   │   ├── index_service.py  # Indexing and vector store operations
│   │   ├── document_service.py # PDF upload and indexing orchestration
│   │   └── chat_service.py   # Query engine and answer generation
│   ├── templates/
│   │   └── index.html        # Web UI (Bootstrap 5)
│   └── utils/
│       └── file_utils.py     # File system helpers
├── docs/
│   └── screenshots/
│       └── home.png    # UI screenshot for README
├── .env.example
└── requirements.txt
```

## How It Works

See [WORKFLOW.md](WORKFLOW.md) for a detailed walkthrough of the indexing and retrieval pipeline.

## License

MIT