"""OpenSearch client for vector storage and search."""
from typing import List, Dict, Optional, Any
from opensearchpy import OpenSearch, RequestsHttpConnection
from opensearchpy.helpers import bulk
from config import Config
import json


class OpenSearchClient:
    """OpenSearch client for document storage and vector search."""
    
    def __init__(self):
        """Initialize OpenSearch client."""
        self.host = Config.OPENSEARCH_HOST
        self.port = Config.OPENSEARCH_PORT
        self.index_name = Config.OPENSEARCH_INDEX_NAME
        
        # Build connection config
        connection_config = {
            'hosts': [{'host': self.host, 'port': self.port}],
            'use_ssl': Config.OPENSEARCH_USE_SSL,
            'verify_certs': Config.OPENSEARCH_VERIFY_CERTS,
            'connection_class': RequestsHttpConnection
        }
        
        if Config.OPENSEARCH_USERNAME and Config.OPENSEARCH_PASSWORD:
            connection_config['http_auth'] = (
                Config.OPENSEARCH_USERNAME,
                Config.OPENSEARCH_PASSWORD
            )
        
        self.client = OpenSearch(**connection_config)
        self._create_index_if_not_exists()
    
    def _create_index_if_not_exists(self):
        """Create OpenSearch index with vector mapping if it doesn't exist."""
        if not self.client.indices.exists(index=self.index_name):
            index_body = {
                "settings": {
                    "index": {
                        "knn": True,
                        "knn.algo_param.ef_search": 100
                    }
                },
                "mappings": {
                    "properties": {
                        "chunk_id": {"type": "keyword"},
                        "text": {"type": "text"},
                        "embedding": {
                            "type": "knn_vector",
                            "dimension": 1536,  # OpenAI text-embedding-3-small dimension
                            "method": {
                                "name": "hnsw",
                                "space_type": "cosinesimil"
                            }
                        },
                        "metadata": {
                            "type": "object",
                            "properties": {
                                "chapter_title": {"type": "text"},
                                "chapter_index": {"type": "integer"},
                                "pdf_path": {"type": "keyword"},
                                "chunk_id": {"type": "keyword"}
                            }
                        }
                    }
                }
            }
            
            try:
                # Try new API (opensearch-py 2.x)
                self.client.indices.create(
                    index=self.index_name,
                    body=index_body
                )
            except TypeError:
                # Fallback to old API
                self.client.indices.create(
                    index=self.index_name,
                    **index_body
                )
    
    def index_documents(self, chunks: List[Dict[str, Any]]) -> bool:
        """
        Index document chunks with embeddings.
        
        Args:
            chunks: List of chunk dictionaries with 'text', 'embedding', and 'metadata'
            
        Returns:
            True if successful
        """
        actions = []
        for chunk in chunks:
            action = {
                "_index": self.index_name,
                "_id": chunk.get("chunk_id", chunk["metadata"].get("chunk_id")),
                "_source": {
                    "chunk_id": chunk.get("chunk_id", chunk["metadata"].get("chunk_id")),
                    "text": chunk["text"],
                    "embedding": chunk["embedding"],
                    "metadata": chunk["metadata"]
                }
            }
            actions.append(action)
        
        success, failed = bulk(self.client, actions, raise_on_error=False)
        
        if failed:
            print(f"Failed to index {len(failed)} documents")
            for item in failed:
                print(f"Error: {item}")
        
        # Refresh index
        self.client.indices.refresh(index=self.index_name)
        
        return len(failed) == 0
    
    def vector_search(self, query_embedding: List[float], top_k: int = 5, 
                     filters: Optional[Dict] = None) -> List[Dict[str, Any]]:
        """
        Perform vector similarity search.
        
        Args:
            query_embedding: Query embedding vector
            top_k: Number of results to return
            filters: Optional filters for metadata
            
        Returns:
            List of search results with text and metadata
        """
        query = {
            "size": top_k,
            "query": {
                "knn": {
                    "embedding": {
                        "vector": query_embedding,
                        "k": top_k
                    }
                }
            },
            "_source": ["text", "metadata", "chunk_id"]
        }
        
        # Add filters if provided
        if filters:
            query["query"] = {
                "bool": {
                    "must": [
                        {
                            "knn": {
                                "embedding": {
                                    "vector": query_embedding,
                                    "k": top_k
                                }
                            }
                        }
                    ],
                    "filter": []
                }
            }
            
            for key, value in filters.items():
                query["query"]["bool"]["filter"].append({
                    "term": {f"metadata.{key}": value}
                })
        
        try:
            # Try new API (opensearch-py 2.x)
            response = self.client.search(index=self.index_name, body=query)
        except TypeError:
            # Fallback to old API
            response = self.client.search(index=self.index_name, **query)
        
        results = []
        for hit in response["hits"]["hits"]:
            results.append({
                "text": hit["_source"]["text"],
                "metadata": hit["_source"].get("metadata", {}),
                "chunk_id": hit["_source"].get("chunk_id"),
                "score": hit["_score"]
            })
        
        return results
    
    def delete_index(self):
        """Delete the index (use with caution)."""
        if self.client.indices.exists(index=self.index_name):
            self.client.indices.delete(index=self.index_name)
    
    def get_index_stats(self) -> Dict[str, Any]:
        """Get statistics about the index."""
        stats = self.client.count(index=self.index_name)
        return {
            "document_count": stats["count"],
            "index_name": self.index_name
        }

