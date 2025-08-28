from typing import List

from src.utils.embeddings.base import BaseEmbedding
import logging as logger

import cohere


class Embeddings(BaseEmbedding):

    def _init_client(self):
        try:
            self.client = cohere.Client(
                api_key=self.provider_api_key
            )
            logger.info(f"Initialized Cohere client with model: {self.model}")
        except ImportError:
            raise Exception("Cohere library not installed. Run: pip install cohere")
        except Exception as e:
            raise Exception(f"Failed to initialize Cohere client: {str(e)}")

    def _generate_single(self, text: str) -> List[float]:
        try:
            response = self.client.embed(
                texts=[text],
                model=self.model,
                input_type="search_document"
            )
            return response.embeddings[0]
        except Exception as e:
            logger.error(f"Cohere embedding generation failed: {str(e)}")
            raise

    def _generate_batch(self, texts: List[str]) -> List[List[float]]:
        """Generate batch embeddings using Cohere API."""
        try:
            response = self.client.embed(
                texts=texts,
                model=self.model,
                input_type="search_document"
            )
            return response.embeddings
        except Exception as e:
            logger.error(f"Cohere batch embedding generation failed: {str(e)}")
            raise