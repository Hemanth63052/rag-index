from src.utils.vector_store.base import BaseVectorStore
from src.config import VectorDBConfig

from typing import List, Dict, Any
import pinecone

import logging as logger

class VectorStore(BaseVectorStore):

    def _init_client(self):
        try:
            api_key = VectorDBConfig.VECTOR_DB_API_KEY
            environment = VectorDBConfig.VECTOR_DB_ENV
            pinecone.init(api_key=api_key, environment=environment)
            self.client = pinecone.Index(self.index_name)
            logger.info(f"Initialized Pinecone index {self.index_name}")
        except ImportError:
            raise Exception("pip install pinecone-client required")

    def upsert_vectors(self, vectors_data: List[Dict[str, Any]]) -> bool:
        try:
            vectors = [(item["id"], item["values"], item.get("metadata", {})) for item in vectors_data]
            batch_size = 100
            for i in range(0, len(vectors), batch_size):
                self.client.upsert(vectors=vectors[i:i+batch_size])
            logger.info(f"Upserted {len(vectors)} vectors into Pinecone")
            return True
        except Exception as e:
            logger.error(f"Pinecone upsert failed: {e}")
            raise
