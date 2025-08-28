from dotenv import load_dotenv
from pydantic_settings import BaseSettings

load_dotenv()


class _EmbeddingConfig(BaseSettings):
    """Configuration settings for embedding service."""

    EMBEDDING_MODEL: str = "text-embedding-3-small"
    EMBEDDING_PROVIDER: str = "openai"  # default to openai, other options are clarify, cohere, huggingface, anthropic, azure, vertexai
    EMBEDDING_API_KEY: str
    EMBEDDING_DIMENSION: int = 1536  # default to openai text-embedding-3-small dimension

class _VectorDBConfig(BaseSettings):
    """Configuration settings for vector database service."""

    VECTOR_DB: str = "pinecone"  # default to pinecone, other options are weaviate, chroma, faiss, qdrant, redis, supabase, pgvector
    VECTOR_DB_API_KEY: str
    VECTOR_DB_ENV: str
    VECTOR_DB_INDEX: str
    VECTOR_DB_NAMESPACE: str = "default"  # default namespace is "default"
    VECTOR_DB_TOP_K: int = 5  # default to 5 results




EmbeddingConfig = _EmbeddingConfig()
VectorDBConfig = _VectorDBConfig()

__all__ = ["EmbeddingConfig", "VectorDBConfig"]

