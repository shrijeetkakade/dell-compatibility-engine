import structlog
from typing import Dict, Any, List
from app.core.openai_client import openai_client
from app.core.qdrant_client import search_vectors, get_qdrant
from app.core.neo4j_client import get_neo4j

logger = structlog.get_logger()

class ChatService:
    async def process_chat(self, message: str, history: List[Dict[str, str]] = None) -> Dict[str, Any]:
        """Process chat message using RAG from Qdrant and Neo4j."""
        logger.info("service_processing_chat", message_length=len(message))
        history = history or []
        
        # 1. Generate query embedding
        query_emb = await openai_client.generate_embedding(message)
        
        # 2. Search Qdrant for semantic documents
        semantic_results = []
        try:
            hits = await search_vectors(query_vector=query_emb, limit=3)
            semantic_results = [hit["payload"].get("text", "") for hit in hits]
        except Exception as e:
            logger.warning("qdrant_search_failed", error=str(e))
            
        # 3. Query Neo4j for graph context
        neo4j = await get_neo4j()
        graph_context = ""
        try:
            # We use a very generic keyword search in the graph for demonstration
            # In a real system, you'd extract entities using NER first
            keywords = [w for w in message.split() if len(w) > 4]
            if keywords:
                query = f"""
                MATCH (n)
                WHERE ANY(k IN $keywords WHERE toLower(n.name) CONTAINS toLower(k) OR toLower(n.version) CONTAINS toLower(k))
                MATCH (n)-[r]-(m)
                RETURN n, r, m LIMIT 10
                """
                records = await neo4j.execute_read(query, {"keywords": keywords})
                graph_context = "\n".join([str(rec) for rec in records])
        except Exception as e:
            logger.warning("neo4j_search_failed", error=str(e))
            
        # 4. Generate final response using OpenAI
        system_prompt = f"""
        You are the Dell Compatibility Intelligence Assistant.
        Answer the user's question using the provided context.
        
        Document Context:
        {' | '.join(semantic_results)}
        
        Knowledge Graph Context:
        {graph_context}
        """
        
        response_text = await openai_client.generate_text(
            prompt=message,
            system_prompt=system_prompt
        )
        
        return {
            "response": response_text,
            "sources": {
                "documents": len(semantic_results),
                "graph_nodes": len(graph_context.split('\n')) if graph_context else 0
            }
        }

chat_service = ChatService()
