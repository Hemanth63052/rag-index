from typing import List

from src.utils.embeddings.base import BaseEmbedding

import logging as logger

import openai

class Embeddings(BaseEmbedding):

    def _init_client(self):
        """Initialize OpenAI client."""
        try:
            self.client = openai.OpenAI(
                api_key=self.provider_api_key
            )
            logger.info(f"Initialized OpenAI client with model: {self.model}")
        except ImportError:
            raise Exception("OpenAI library not installed. Run: pip install openai")
        except Exception as e:
            raise Exception(f"Failed to initialize OpenAI client: {str(e)}")

    def _generate_single(self, text: str) -> List[float]:
        """Generate embedding for a single text input."""
        try:
            response = self.client.embeddings.create(
                model=self.model,
                input=text
            )
            embedding = response['data'][0]['embedding']
            logger.info(f"Generated embedding of length {len(embedding)} for text.")
            return embedding
        except Exception as e:
            raise Exception(f"Failed to generate embedding: {str(e)}")

    def _generate_batch(self, texts: List[str]) -> List[List[float]]:
        """Generate batch embeddings using OpenAI API."""
        try:
            response = self.client.embeddings.create(
                input=texts,
                model=self.model
            )
            return [item.embedding for item in response.data]
        except Exception as e:
            logger.error(f"OpenAI batch embedding generation failed: {str(e)}")
            raise
