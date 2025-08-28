import hashlib

from src.config import EmbeddingConfig

from typing import List, Dict, Any

from abc import ABC, abstractmethod


class BaseEmbedding(ABC):

    def __init__(self):
        self.provider = EmbeddingConfig.EMBEDDING_PROVIDER.lower()
        self.model = EmbeddingConfig.EMBEDDING_MODEL
        self.dimension = EmbeddingConfig.EMBEDDING_DIMENSION
        self.provider_api_key = EmbeddingConfig.EMBEDDING_API_KEY

        # Initialize the appropriate client
        self._init_client()

        # Simple in-memory cache for duplicate content
        self._cache = {}
        self._cache_max_size = 1000
        self._cache_requests = 0
        self._cache_hits = 0

    # ------------ Abstract Methods ------------
    @abstractmethod
    def _init_client(self):
        """
        Initialize the embedding provider client.
        """
        raise NotImplementedError("_init_client method must be implemented in subclasses")

    @abstractmethod
    def _generate_single(self, text: str) -> List[float]:
        """Provider-specific embedding for single text."""
        pass

    @abstractmethod
    def _generate_batch(self, texts: List[str]) -> List[List[float]]:
        """Provider-specific embedding for a batch of texts."""
        pass

    # -------------------- COMMON LOGIC --------------------
    def generate_embedding(self, text: str) -> List[float]:
        """Generate embedding for a single text (with caching)."""
        if not text.strip():
            raise ValueError("Cannot generate embedding for empty text")

        cache_key = self._get_cache_key(text)
        self._cache_requests += 1

        if cache_key in self._cache:
            self._cache_hits += 1
            return self._cache[cache_key]

        embedding = self._generate_single(text)
        self._cache_embedding(cache_key, embedding)
        return embedding

    def generate_batch_embeddings(self, texts: List[str], batch_size: int = 100) -> List[List[float]]:
        """Generate embeddings for multiple texts in batches."""
        if not texts:
            return []

        embeddings = []
        for i in range(0, len(texts), batch_size):
            batch = texts[i:i + batch_size]
            try:
                batch_embeddings = self._generate_batch(batch)
                embeddings.extend(batch_embeddings)
            except Exception:
                # Fallback to single text processing
                for text in batch:
                    try:
                        embeddings.append(self.generate_embedding(text))
                    except Exception:
                        embeddings.append([0.0] * self.dimension)
        return embeddings


    # -------------------- CACHING LOGIC --------------------
    def _get_cache_key(self, text: str) -> str:
        """Generate cache key for text."""
        content = f"{self.provider}:{self.model}:{text}"
        return hashlib.md5(content.encode()).hexdigest()

    def _cache_embedding(self, key: str, embedding: List[float]):
        """Cache an embedding with size limit."""
        if len(self._cache) >= self._cache_max_size:
            # Remove oldest entry (simple FIFO)
            oldest_key = next(iter(self._cache))
            del self._cache[oldest_key]

        self._cache[key] = embedding

    def clear_cache(self):
        """Clear the embedding cache."""
        self._cache.clear()
        # logger.info("Embedding cache cleared")

    def get_cache_stats(self) -> Dict[str, Any]:
        """Get cache statistics."""
        return {
            "cache_size": len(self._cache),
            "max_cache_size": self._cache_max_size,
            "hit_rate": getattr(self, '_cache_hits', 0) / max(getattr(self, '_cache_requests', 1), 1)
        }

    def validate_embedding_dimension(self, embedding: List[float]) -> bool:
        """
        Validate that embedding has correct dimensions.

        Args:
            embedding: Embedding vector

        Returns:
            True if valid
        """
        return len(embedding) == self.dimension

    def get_provider_info(self) -> Dict[str, Any]:
        """
        Get information about the current embedding provider.

        Returns:
            Provider information dictionary
        """
        return {
            "provider": self.provider,
            "model": self.model,
            "dimension": self.dimension,
            "cache_enabled": True,
            "cache_size": len(self._cache)
        }
