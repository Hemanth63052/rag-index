from typing import List, Dict, Any

from src.utils.vector_store.base import BaseVectorStore

from src.config import VectorDBConfig

import logging as logger

class VectorStore(BaseVectorStore):
    
    def _init_client(self):
        try:
            import weaviate
            url = VectorDBConfig.VECTOR_DB_ENV
            api_key = VectorDBConfig.VECTOR_DB_API_KEY
            auth = weaviate.AuthApiKey(api_key=api_key) if api_key else None
            self.client = weaviate.Client(url=url, auth_client_secret=auth)
            logger.info(f"Initialized Weaviate at {url}")
        except ImportError:
            raise Exception("pip install weaviate-client required")

    def upsert_vectors(self, vectors_data: List[Dict[str, Any]]) -> bool:
        try:
            with self.client.batch as batch:
                for item in vectors_data:
                    batch.add_data_object(
                        data_object=item.get("metadata", {}),
                        class_name=self.index_name,
                        uuid=item["id"],
                        vector=item["values"]
                    )
            logger.info(f"Upserted {len(vectors_data)} vectors into Weaviate")
            return True
        except Exception as e:
            logger.error(f"Weaviate upsert failed: {e}")
            raise
