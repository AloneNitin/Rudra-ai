"""Optional HTTP API. Install with: pip install '.[api]'"""
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from .assistant import RudraAssistant
from .config import RudraConfig

app = FastAPI(title="Rudra AI API", version="0.1.0")
assistant = RudraAssistant(RudraConfig.from_env())
class ChatRequest(BaseModel):
    message: str
class ChatResponse(BaseModel):
    answer: str
    language: str
    provider: str
    model: str

@app.get("/health")
def health(): return {"status":"ok","service":"rudra-ai"}

@app.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest):
    try: return assistant.chat(request.message)
    except Exception as exc: raise HTTPException(status_code=503, detail=str(exc)) from exc
