from fastapi import FastAPI
from pydantic import BaseModel
from agent import run_agent

app = FastAPI(title="GitHub Health Agent")

class RepoRequest(BaseModel):
    repo: str

@app.get("/")
def root():
    return {
        "status": "running",
        "message": "GitHub Health Agent is live!",
        "usage": "POST /analyze with body: {repo: 'owner/repo'}"
    }

@app.post("/analyze")
async def analyze(request: RepoRequest):
    result = await run_agent(request.repo)
    return {
        "repo": request.repo,
        "health_report": result
    }
