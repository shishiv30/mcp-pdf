"""MCP Server for PDF document Q&A."""
import asyncio
from typing import Any, Sequence
from mcp.server import Server
from mcp.server.models import InitializationOptions
from mcp.server.stdio import stdio_server
from mcp.types import (
    Resource,
    Tool,
    TextContent,
    ImageContent,
    EmbeddedResource,
    LoggingLevel
)
from qa_service import QAService
from opensearch_client import OpenSearchClient
from config import Config
import json


# Initialize services
qa_service = QAService()
opensearch_client = OpenSearchClient()

# Create MCP server
app = Server("pdf-qa-assistant")


@app.list_resources()
async def list_resources() -> list[Resource]:
    """List available resources."""
    stats = opensearch_client.get_index_stats()
    return [
        Resource(
            uri="pdf-database://stats",
            name="PDF Database Statistics",
            description=f"Database contains {stats['document_count']} document chunks",
            mimeType="application/json"
        )
    ]


@app.get_resource()
async def get_resource(uri: str) -> str:
    """Get resource content."""
    if uri == "pdf-database://stats":
        stats = opensearch_client.get_index_stats()
        return json.dumps(stats, indent=2, ensure_ascii=False)
    raise ValueError(f"Unknown resource: {uri}")


@app.list_tools()
async def list_tools() -> list[Tool]:
    """List available tools."""
    return [
        Tool(
            name="ask_question",
            description="Ask a question about the PDF document. The system will search for relevant content and provide an answer based on the document.",
            inputSchema={
                "type": "object",
                "properties": {
                    "question": {
                        "type": "string",
                        "description": "The question to ask about the PDF document"
                    },
                    "top_k": {
                        "type": "integer",
                        "description": "Number of context chunks to retrieve (default: 5)",
                        "default": 5
                    }
                },
                "required": ["question"]
            }
        ),
        Tool(
            name="get_database_stats",
            description="Get statistics about the PDF database",
            inputSchema={
                "type": "object",
                "properties": {}
            }
        )
    ]


@app.call_tool()
async def call_tool(name: str, arguments: dict[str, Any] | None) -> Sequence[TextContent | ImageContent | EmbeddedResource]:
    """Handle tool calls."""
    if name == "ask_question":
        question = arguments.get("question", "") if arguments else ""
        top_k = arguments.get("top_k", 5) if arguments else 5
        
        if not question:
            return [TextContent(
                type="text",
                text="Error: Question is required"
            )]
        
        # Get answer from QA service
        result = qa_service.answer_question(question, top_k=top_k)
        
        # Format response
        response_text = f"**问题：** {result['metadata']['question']}\n\n"
        response_text += f"**回答：**\n{result['answer']}\n\n"
        
        if result['sources']:
            response_text += "**参考来源：**\n"
            for i, source in enumerate(result['sources'], 1):
                response_text += f"{i}. {source['chapter']} (相似度: {source['score']:.3f})\n"
                response_text += f"   {source['text_preview']}\n\n"
        
        response_text += f"\n*检索了 {result['metadata']['chunks_retrieved']} 个相关文档块*"
        
        return [TextContent(
            type="text",
            text=response_text
        )]
    
    elif name == "get_database_stats":
        stats = opensearch_client.get_index_stats()
        stats_text = json.dumps(stats, indent=2, ensure_ascii=False)
        return [TextContent(
            type="text",
            text=f"**数据库统计信息：**\n```json\n{stats_text}\n```"
        )]
    
    else:
        raise ValueError(f"Unknown tool: {name}")


async def main():
    """Run the MCP server."""
    async with stdio_server() as (read_stream, write_stream):
        await app.run(
            read_stream,
            write_stream,
            InitializationOptions(
                server_name="pdf-qa-assistant",
                server_version="1.0.0",
                capabilities=app.get_capabilities(
                    notification_options=None,
                    experimental_capabilities=None
                )
            )
        )


if __name__ == "__main__":
    asyncio.run(main())

