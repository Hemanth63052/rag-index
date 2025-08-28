import os
from typing import List, Dict, Any

from src.utils.vector_store.base import BaseVectorStore

from src.config import VectorDBConfig

import logging as logger


class VectorStore(BaseVectorStore):

    def _init_client(self):
        try:
            from opensearchpy import OpenSearch
            host = os.environ.get("OPENSEARCH_HOST", "localhost")
            port = int(os.environ.get("OPENSEARCH_PORT", "9200"))
            auth = (
                os.environ.get("OPENSEARCH_USERNAME", "admin"),
                os.environ.get("OPENSEARCH_PASSWORD", "admin")
            )
            use_ssl = os.environ.get("OPENSEARCH_USE_SSL", "false").lower() == "true"
            self.client = OpenSearch(
                hosts=[{"host": host, "port": port}],
                http_auth=auth,
                use_ssl=use_ssl,
                verify_certs=False,
                ssl_show_warn=False,
            )
            logger.info(f"Initialized OpenSearch at {host}:{port}")
        except ImportError:
            raise Exception("pip install opensearch-py required")

    def upsert_vectors(self, vectors_data: List[Dict[str, Any]]) -> bool:
        try:
            from opensearchpy.helpers import bulk
            actions = [
                {
                    "_op_type": "index",
                    "_index": self.index_name,
                    "_id": item["id"],
                    "_source": {"vector": item["values"], **item.get("metadata", {})},
                }
                for item in vectors_data
            ]
            bulk(self.client, actions)
            logger.info(f"Upserted {len(vectors_data)} vectors into OpenSearch")
            return True
        except Exception as e:
            logger.error(f"OpenSearch upsert failed: {e}")
            raise