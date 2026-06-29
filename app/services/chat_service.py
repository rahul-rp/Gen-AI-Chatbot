from app.core.config import settings
from app.services.index_service import IndexService


class ChatService:

    def __init__(self):
        self.index_service = IndexService()

    def ask(self, question: str) -> str:
        index = self.index_service.get_index()

        # as_query_engine wraps the index with a retrieval + synthesis pipeline:
        # similarity_top_k controls how many of the most semantically similar
        # chunks are retrieved from ChromaDB to use as context for the LLM.
        query_engine = index.as_query_engine(
            similarity_top_k=settings.TOP_K
        )

        # Embeds the question, retrieves top-K chunks, then sends them with
        # the question to the LLM to synthesize a grounded answer.
        response = query_engine.query(question)

        return str(response)