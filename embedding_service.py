"""Embedding generation service."""
from typing import List, Optional
from openai import OpenAI
from anthropic import Anthropic
from config import Config


class EmbeddingService:
    """Generate embeddings for text chunks."""
    
    def __init__(self):
        """Initialize embedding service."""
        self.provider = Config.EMBEDDING_PROVIDER
        self.model = Config.EMBEDDING_MODEL
        
        if self.provider == "openai":
            if not Config.OPENAI_API_KEY:
                raise ValueError("OPENAI_API_KEY is required for OpenAI embeddings")
            self.openai_client = OpenAI(api_key=Config.OPENAI_API_KEY)
        elif self.provider == "anthropic":
            if not Config.ANTHROPIC_API_KEY:
                raise ValueError("ANTHROPIC_API_KEY is required for Anthropic embeddings")
            self.anthropic_client = Anthropic(api_key=Config.ANTHROPIC_API_KEY)
            # Anthropic doesn't have embedding API, use OpenAI as fallback
            if Config.OPENAI_API_KEY:
                self.openai_client = OpenAI(api_key=Config.OPENAI_API_KEY)
            else:
                raise ValueError("OPENAI_API_KEY is required when using Anthropic provider (for embeddings)")
        else:
            raise ValueError(f"Unsupported embedding provider: {self.provider}")
    
    def generate_embedding(self, text: str) -> List[float]:
        """
        Generate embedding for a single text.
        
        Args:
            text: Text to embed
            
        Returns:
            Embedding vector
        """
        if self.provider == "openai" or self.provider == "anthropic":
            # Both use OpenAI for embeddings
            response = self.openai_client.embeddings.create(
                model=self.model,
                input=text
            )
            return response.data[0].embedding
        else:
            raise ValueError(f"Unsupported provider: {self.provider}")
    
    def generate_embeddings_batch(self, texts: List[str]) -> List[List[float]]:
        """
        Generate embeddings for multiple texts.
        
        Args:
            texts: List of texts to embed
            
        Returns:
            List of embedding vectors
        """
        if self.provider == "openai" or self.provider == "anthropic":
            # Both use OpenAI for embeddings
            response = self.openai_client.embeddings.create(
                model=self.model,
                input=texts
            )
            return [item.embedding for item in response.data]
        else:
            # Fallback to individual calls
            return [self.generate_embedding(text) for text in texts]

