from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from backend.model import generate_code

# ─── App ────────────────────────────────────────────────────────
app = FastAPI(
    title="AI Code Generator API",
    description="Generate code from natural language prompts using a local Hugging Face LLM.",
    version="1.0.0",
)

# Allow Streamlit (or any local frontend) to call the API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ─── Schemas ────────────────────────────────────────────────────
class CodeRequest(BaseModel):
    prompt: str
    language: str
    explain: bool = False

class CodeResponse(BaseModel):
    generated_code: str

# ─── Health Check ───────────────────────────────────────────────
@app.get("/health")
async def health():
    return {"status": "ok"}

# ─── Code Generation Endpoint ──────────────────────────────────
@app.post("/generate-code", response_model=CodeResponse)
async def generate(request: CodeRequest):
    if not request.prompt.strip():
        raise HTTPException(status_code=400, detail="Prompt cannot be empty.")
    try:
        result = generate_code(request.prompt, request.language, request.explain)
        return CodeResponse(generated_code=result)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Code generation failed: {str(e)}")
