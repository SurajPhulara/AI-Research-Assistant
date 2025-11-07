"""
AI Research Assistant - FastAPI Backend
Multi-agent RAG system for arXiv paper research
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
import os
from dotenv import load_dotenv

from agents.orchestrator import ResearchOrchestrator

load_dotenv()

app = FastAPI(
    title="AI Research Assistant API",
    description="Multi-agent RAG system for arXiv paper research",
    version="1.0.0"
)

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=os.getenv("CORS_ORIGINS", "http://localhost:3000").split(","),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize orchestrator
orchestrator = ResearchOrchestrator()


class QueryRequest(BaseModel):
    query: str
    max_papers: Optional[int] = 5


class Citation(BaseModel):
    paper_id: str
    title: str
    authors: List[str]
    url: str
    excerpt: str


class QueryResponse(BaseModel):
    answer: str
    citations: List[Citation]
    papers_analyzed: List[str]


@app.get("/")
async def root():
    return {
        "message": "AI Research Assistant API",
        "version": "1.0.0",
        "status": "operational"
    }


@app.get("/health")
async def health_check():
    return {"status": "healthy"}


@app.post("/query", response_model=QueryResponse)
async def query_research(request: QueryRequest):
    """
    Main endpoint for research queries.
    Routes query through multi-agent system.
    """
    try:
        result = await orchestrator.process_query(
            query=request.query,
            max_papers=request.max_papers or 5
        )
        
        return QueryResponse(
            answer=result["answer"],
            citations=result["citations"],
            papers_analyzed=result["papers_analyzed"]
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

