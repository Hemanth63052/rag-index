import os
import logging
from typing import List, Dict, Any
from abc import ABC, abstractmethod

logger = logging.getLogger(__name__)


# ---------------- Base Class ---------------- #
class BaseVectorStore(ABC):
    def __init__(self, index_name: str):
        self.index_name = index_name
        self.client = None
        self._init_client()

    @abstractmethod
    def _init_client(self):
        """Initialize provider client"""
        pass

    @abstractmethod
    def upsert_vectors(self, vectors_data: List[Dict[str, Any]]) -> bool:
        """Upsert vectors into provider"""
        pass
