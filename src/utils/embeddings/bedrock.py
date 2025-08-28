import json
from typing import List

from src.utils.embeddings.base import BaseEmbedding
import boto3
import logging as logger

class Embeddings(BaseEmbedding):

    def _init_client(self):
        """Initialize AWS Bedrock client."""
        try:
            self.client = boto3.client('bedrock-runtime')
            logger.info(f"Initialized Bedrock client with model: {self.model}")
        except Exception as e:
            raise Exception(f"Failed to initialize Bedrock client: {str(e)}")

    def _generate_single(self, text: str) -> List[float]:
        """Generate embedding using AWS Bedrock."""
        try:
            body = json.dumps({
                "inputText": text
            })

            response = self.client.invoke_model(
                body=body,
                modelId=self.model,
                contentType="application/json",
                accept="application/json"
            )

            response_body = json.loads(response['body'].read())
            return response_body['embedding']

        except Exception as e:
            logger.error(f"Bedrock embedding generation failed: {str(e)}")
            raise

    def _generate_batch(self, texts: List[str]) -> List[List[float]]:
        """Generate embeddings for a batch of texts using AWS Bedrock."""
        try:
            body = json.dumps({
                "inputTextList": texts
            })

            response = self.client.invoke_model(
                body=body,
                modelId=self.model,
                contentType="application/json",
                accept="application/json"
            )

            response_body = json.loads(response['body'].read())
            return response_body['embeddingList']

        except Exception as e:
            logger.error(f"Bedrock batch embedding generation failed: {str(e)}")
            raise
