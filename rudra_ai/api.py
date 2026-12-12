"""Optional localhost HTTP API."""
from fastapi import FastAPI, HTTPException, UploadFile, File, Form
from pydantic import BaseModel
from .assistant import RudraAssistant
from .config import RudraConfig
from .knowledge import KnowledgeError
from .source_catalog import list_sources, get_source
from .github_discovery import discover_github_datasets, GitHubDiscoveryError

app=FastAPI(title="Rudra AI API",version="0.2.0")
assistant=RudraAssistant(RudraConfig.from_env())

class ChatRequest(BaseModel):
    message:str
    remember:bool=False
class SearchRequest(BaseModel):
    query:str

@app.get("/health")
def health(): return {"status":"ok","service":"rudra-ai","provider":"local-ollama"}

@app.post("/chat")
def chat(request:ChatRequest):
    try: return assistant.chat(request.message,remember=request.remember)
    except Exception as exc: raise HTTPException(status_code=503,detail=str(exc)) from exc

@app.get("/knowledge/sources")
def list_knowledge_sources(category:str|None=None, q:str|None=None):
    """List curated source metadata only; this endpoint never downloads or indexes data."""
    return {"sources":list_sources(category=category,query=q)}

@app.get("/knowledge/sources/{source_id}")
def knowledge_source_detail(source_id:str):
    source=get_source(source_id)
    if source is None: raise HTTPException(status_code=404,detail="Unknown knowledge source")
    return {"source":source}

@app.get("/knowledge/github/discover")
def discover_github_open_data(q:str, limit:int=10):
    """Search public GitHub repository metadata only; never downloads repository content."""
    try:
        return discover_github_datasets(q,limit)
    except GitHubDiscoveryError as exc:
        raise HTTPException(status_code=400,detail=str(exc)) from exc

@app.get("/knowledge")
def list_knowledge(): return {"documents":assistant.knowledge.list_documents()}

@app.post("/knowledge/upload")
async def upload_knowledge(file:UploadFile=File(...),approved:bool=Form(False),source_id:str|None=Form(None),source_title:str|None=Form(None),source_url:str|None=Form(None),licence:str|None=Form(None),attribution:str|None=Form(None),licence_reviewed:bool=Form(False)):
    if not approved: raise HTTPException(status_code=403,detail="Explicit approval is required to add this file.")
    try:
        raw=await file.read(25*1024*1024+1)
        return assistant.knowledge.add_file(file.filename or "upload.txt",raw,approved=True,source_id=source_id,source_title=source_title,source_url=source_url,licence=licence,attribution=attribution,licence_reviewed=licence_reviewed)
    except (KnowledgeError,PermissionError) as exc: raise HTTPException(status_code=400,detail=str(exc)) from exc
    finally: await file.close()

@app.post("/knowledge/search")
def search_knowledge(request:SearchRequest): return {"results":assistant.knowledge.search(request.query)}

@app.delete("/knowledge/{name}")
def delete_knowledge(name:str,approved:bool=False):
    if not approved: raise HTTPException(status_code=403,detail="Explicit approval is required to delete a knowledge file.")
    return {"deleted":assistant.knowledge.delete_document(name,approved=True)}
