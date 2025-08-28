import json
import os
from typing import List, Dict, Any

from src.utils.vector_store.base import BaseVectorStore

import logging as logger

class VectorStore(BaseVectorStore):

    def _init_client(self):
        try:
            import psycopg2
            from psycopg2.extras import Json

            host = os.environ.get("PGVECTOR_HOST", "localhost")
            port = int(os.environ.get("PGVECTOR_PORT", "5432"))
            user = os.environ.get("PGVECTOR_USER", "postgres")
            password = os.environ.get("PGVECTOR_PASSWORD", "postgres")
            database = os.environ.get("PGVECTOR_DB", "postgres")

            self.conn = psycopg2.connect(
                host=host, port=port, user=user, password=password, dbname=database
            )
            self.conn.autocommit = True
            self.cur = self.conn.cursor()

            # Ensure table exists
            self.cur.execute(f"""
                CREATE TABLE IF NOT EXISTS {self.index_name} (
                    id TEXT PRIMARY KEY,
                    embedding VECTOR,
                    metadata JSONB
                );
            """)

            logger.info(f"Initialized PGVector on {host}:{port}, table={self.index_name}")
        except ImportError:
            raise Exception("pip install psycopg2-binary required for PGVector")
        except Exception as e:
            raise Exception(f"Failed to initialize PGVector: {e}")

    def upsert_vectors(self, vectors_data: List[Dict[str, Any]]) -> bool:
        try:
            for item in vectors_data:
                self.cur.execute(
                    f"""
                    INSERT INTO {self.index_name} (id, embedding, metadata)
                    VALUES (%s, %s, %s)
                    ON CONFLICT (id) DO UPDATE
                    SET embedding = EXCLUDED.embedding,
                        metadata = EXCLUDED.metadata;
                    """,
                    (
                        item["id"],
                        item["values"],  # PGVector takes raw list/array
                        json.dumps(item.get("metadata", {})),
                    ),
                )
            logger.info(f"Upserted {len(vectors_data)} vectors into PGVector")
            return True
        except Exception as e:
            logger.error(f"PGVector upsert failed: {e}")
            raise