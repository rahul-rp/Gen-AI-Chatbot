import chromadb

from llama_index.core import SimpleDirectoryReader
from llama_index.core import StorageContext
from llama_index.core import VectorStoreIndex

from llama_index.vector_stores.chroma import ChromaVectorStore

from app.core.config import settings


class IndexService:

    def __init__(self):
        # PersistentClient writes the vector store to disk so embeddings survive restarts.
        client = chromadb.PersistentClient(
            path=settings.CHROMA_DB_PATH
        )

        # get_or_create_collection is idempotent — safe to call on every startup.
        self.collection = client.get_or_create_collection(
            settings.CHROMA_COLLECTION
        )

        # Adapter that connects LlamaIndex to the ChromaDB collection.
        self.vector_store = ChromaVectorStore(
            chroma_collection=self.collection
        )

    def index_pdf(self, pdf_path: str):
        # Parse the PDF into LlamaIndex Document objects.
        documents = SimpleDirectoryReader(
            input_files=[pdf_path]
        ).load_data()

        # StorageContext tells LlamaIndex where to persist vectors (ChromaDB here).
        storage_context = StorageContext.from_defaults(
            vector_store=self.vector_store
        )

        # Chunks each document, generates embeddings via the configured embed_model,
        # and stores the resulting vectors in ChromaDB. Return value is discarded
        # because the data is persisted in ChromaDB and not needed in memory.
        VectorStoreIndex.from_documents(
            documents,
            storage_context=storage_context,
        )

    def get_index(self):
        storage_context = StorageContext.from_defaults(
            vector_store=self.vector_store
        )

        # Loads the index from the existing ChromaDB collection without re-embedding.
        # Used by the query engine at chat time.
        return VectorStoreIndex.from_vector_store(
            vector_store=self.vector_store,
            storage_context=storage_context,
        )