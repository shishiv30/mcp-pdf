"""Question-Answering service using LLM and vector search."""
from typing import List, Dict, Optional, Any
import openai
from anthropic import Anthropic
from config import Config
from embedding_service import EmbeddingService
from opensearch_client import OpenSearchClient


class QAService:
    """Question-Answering service with RAG (Retrieval-Augmented Generation)."""
    
    def __init__(self):
        """Initialize QA service."""
        self.embedding_service = EmbeddingService()
        self.opensearch_client = OpenSearchClient()
        self.llm_provider = Config.LLM_PROVIDER
        self.llm_model = Config.LLM_MODEL
        self.temperature = Config.LLM_TEMPERATURE
        self.max_tokens = Config.LLM_MAX_TOKENS
        self.top_k = Config.TOP_K
        
        if self.llm_provider == "openai":
            if not Config.OPENAI_API_KEY:
                raise ValueError("OPENAI_API_KEY is required for OpenAI LLM")
            self.openai_client = openai.OpenAI(api_key=Config.OPENAI_API_KEY)
        elif self.llm_provider == "anthropic":
            if not Config.ANTHROPIC_API_KEY:
                raise ValueError("ANTHROPIC_API_KEY is required for Anthropic LLM")
            self.anthropic_client = Anthropic(api_key=Config.ANTHROPIC_API_KEY)
        else:
            raise ValueError(f"Unsupported LLM provider: {self.llm_provider}")
    
    def _construct_prompt(self, question: str, context_chunks: List[Dict[str, Any]]) -> str:
        """
        Construct LLM prompt with retrieved context.
        
        Args:
            question: User's question
            context_chunks: Retrieved context chunks from vector search
            
        Returns:
            Formatted prompt string
        """
        context_text = "\n\n".join([
            f"[来源: {chunk.get('metadata', {}).get('chapter_title', '未知章节')}]\n{chunk['text']}"
            for chunk in context_chunks
        ])
        
        prompt = f"""你是一个专业的文档问答助手。请基于以下文档内容回答用户的问题。

文档内容：
{context_text}

用户问题：{question}

请遵循以下要求：
1. 基于提供的文档内容回答问题，不要编造信息
2. 如果文档中没有相关信息，请明确说明
3. 回答要准确、简洁、有条理
4. 如果引用了文档内容，请注明来源章节

回答："""
        
        return prompt
    
    def answer_question(self, question: str, top_k: Optional[int] = None) -> Dict[str, any]:
        """
        Answer a question using RAG pipeline.
        
        Args:
            question: User's question
            top_k: Number of context chunks to retrieve (defaults to config value)
            
        Returns:
            Dictionary with answer, sources, and metadata
        """
        top_k = top_k or self.top_k
        
        # Step 1: Generate question embedding
        question_embedding = self.embedding_service.generate_embedding(question)
        
        # Step 2: Vector search (Top-K)
        context_chunks = self.opensearch_client.vector_search(
            query_embedding=question_embedding,
            top_k=top_k
        )
        
        if not context_chunks:
            return {
                "answer": "抱歉，我在文档中没有找到相关信息。",
                "sources": [],
                "metadata": {
                    "question": question,
                    "chunks_retrieved": 0
                }
            }
        
        # Step 3: Construct LLM prompt
        prompt = self._construct_prompt(question, context_chunks)
        
        # Step 4: Generate LLM response
        if self.llm_provider == "openai":
            response = self.openai_client.chat.completions.create(
                model=self.llm_model,
                messages=[
                    {"role": "system", "content": "你是一个专业的文档问答助手。"},
                    {"role": "user", "content": prompt}
                ],
                temperature=self.temperature,
                max_tokens=self.max_tokens
            )
            answer = response.choices[0].message.content
        elif self.llm_provider == "anthropic":
            response = self.anthropic_client.messages.create(
                model=self.llm_model,
                max_tokens=self.max_tokens,
                temperature=self.temperature,
                system="你是一个专业的文档问答助手。",
                messages=[
                    {"role": "user", "content": prompt}
                ]
            )
            answer = response.content[0].text
        else:
            raise ValueError(f"Unsupported LLM provider: {self.llm_provider}")
        
        # Extract sources
        sources = [
            {
                "chapter": chunk.get("metadata", {}).get("chapter_title", "未知章节"),
                "text_preview": chunk["text"][:200] + "..." if len(chunk["text"]) > 200 else chunk["text"],
                "score": chunk.get("score", 0)
            }
            for chunk in context_chunks
        ]
        
        return {
            "answer": answer,
            "sources": sources,
            "metadata": {
                "question": question,
                "chunks_retrieved": len(context_chunks),
                "model": self.llm_model,
                "provider": self.llm_provider
            }
        }

