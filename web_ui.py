"""Web UI for PDF Q&A service."""
from fastapi import FastAPI, Request, Form
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from qa_service import QAService
from opensearch_client import OpenSearchClient
from config import Config
import uvicorn


app = FastAPI(title="PDF Q&A Assistant")
templates = Jinja2Templates(directory="templates")

# Initialize services
qa_service = QAService()
opensearch_client = OpenSearchClient()


@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    """Home page with chat interface."""
    stats = opensearch_client.get_index_stats()
    return templates.TemplateResponse("index.html", {
        "request": request,
        "stats": stats
    })


@app.post("/api/ask")
async def ask_question(question: str = Form(...), top_k: int = Form(5)):
    """API endpoint for asking questions."""
    try:
        result = qa_service.answer_question(question, top_k=top_k)
        return JSONResponse({
            "success": True,
            "data": result
        })
    except Exception as e:
        return JSONResponse({
            "success": False,
            "error": str(e)
        }, status_code=500)


@app.get("/api/stats")
async def get_stats():
    """Get database statistics."""
    stats = opensearch_client.get_index_stats()
    return JSONResponse({
        "success": True,
        "data": stats
    })


if __name__ == "__main__":
    uvicorn.run(
        app,
        host=Config.WEB_UI_HOST,
        port=Config.WEB_UI_PORT
    )

