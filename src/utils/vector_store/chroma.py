import os
from typing import List, Dict, Any

from src.utils.vector_store.base import BaseVectorStore

from src.config import VectorDBConfig

import logging as logger


class VectorStore(BaseVectorStore):

    def _init_client(self):
        try:
            import chromadb
            host = os.environ.get("CHROMA_HOST", "localhost")
            port = int(os.environ.get("CHROMA_PORT", "8000"))
            self.client = chromadb.HttpClient(host=host, port=port)
            self.collection = self.client.get_or_create_collection(name=self.index_name)
            logger.info(f"Initialized Chroma at {host}:{port}")
        except ImportError:
            raise Exception("pip install chromadb required")

    def upsert_vectors(self, vectors_data: List[Dict[str, Any]]) -> bool:
        try:
            ids = [item["id"] for item in vectors_data]
            embeddings = [item["values"] for item in vectors_data]
            metadata = [item.get("metadata", {}) for item in vectors_data]
            self.collection.add(ids=ids, embeddings=embeddings, metadatas=metadata)
            logger.info(f"Upserted {len(vectors_data)} vectors into Chroma")
            return True
        except Exception as e:
            logger.error(f"Chroma upsert failed: {e}")
            raise
