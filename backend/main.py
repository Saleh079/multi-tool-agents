import sys
sys.path.insert(0, ".")

from fastapi import FastAPI, HTTPException
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from agent import run_agent
from multi_agent import generate_quality_post
from tools.web_search import web_search
from chat_handler import handle_chat


app = FastAPI(title="Multi-Tool Reasoning Agent")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

class Query(BaseModel):
    message: str

class PostRequest(BaseModel):
    topic: str
    author_name: str = "Author"
    author_background: str = ""
    personal_context: str = ""
    min_score: int = 75
    max_iterations: int = 3

@app.post("/chat")
def chat(query: Query):
    try:
        result = handle_chat(query.message)
        return result
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Chat failed: {str(e)}"
        )
@app.post("/generate-post")
def generate_post(request: PostRequest):
    # Step 1: Search for news
    news = web_search.invoke(request.topic)
    
    # Step 2: Multi-agent quality loop
    try:
        result = generate_quality_post(topic=request.topic,
                                       news_context=news,
                                       author_name=request.author_name,
                                       author_background=request.author_background,
                                       personal_context=request.personal_context,
                                       min_score=request.min_score,
                                       max_iterations=request.max_iterations
                                       )
    except Exception as e:
        raise HTTPException(status_code=500,
                            detail=f"Post generation failed: {str(e)}"
                            )
    
    return {
        "topic": request.topic,
        "news_summary": news[:500] + "...",
        "iterations": len(result["iterations"]),
        "final_score": result["final_score"],
        "passed": result["passed"],
        "final_post": result["final_post"],
        "iteration_details": result["iterations"]
    }

@app.get("/health")
def health():
    return {"status": "healthy"}