import os
import sys
import shutil
import json
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel

# Ensure code_heal is on sys.path
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE_DIR)

from code_heal.orchestrator import AutoHealOrchestrator, HISTORY_FILE

app = FastAPI(title="AI Code Healer Dashboard", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

PROJECTS_DIR = os.path.join(BASE_DIR, "examples")
TEMPLATES_DIR = os.path.join(PROJECTS_DIR, ".templates")

PROJECT_CATALOG = [
    {
        "id": "broken_project",
        "name": "Inventory & Price Calculator",
        "category": "Standard Library & Math",
        "command": "python examples/broken_project/app.py",
        "file": "examples/broken_project/app.py",
        "template": "broken_project_app.py",
        "description": "Fails with missing import math, ZeroDivisionError, and function typo 'calculat_price'."
    },
    {
        "id": "broken_api",
        "name": "REST API Request Processor",
        "category": "Web Services & Data Serialization",
        "command": "python examples/broken_api/app.py",
        "file": "examples/broken_api/app.py",
        "template": "broken_api_app.py",
        "description": "Fails with missing json module, KeyError on dictionary lookup, and string concatenation TypeError."
    },
    {
        "id": "broken_pipeline",
        "name": "ETL Batch Ingestion Pipeline",
        "category": "Data Engineering & Batch Jobs",
        "command": "python examples/broken_pipeline/pipeline.py",
        "file": "examples/broken_pipeline/pipeline.py",
        "template": "broken_pipeline_pipeline.py",
        "description": "Fails with missing time import, list IndexError on empty batch slice, and zero-division on metrics."
    },
    {
        "id": "broken_calculator",
        "name": "Metrics Metric Evaluator",
        "category": "Syntax & Arithmetic",
        "command": "python examples/broken_calculator/calc.py",
        "file": "examples/broken_calculator/calc.py",
        "template": "broken_calculator_calc.py",
        "description": "Fails with missing colon SyntaxError on if statement, followed by typo 'multply'."
    }
]

class HealRequest(BaseModel):
    command: str
    project_id: str

class ResetRequest(BaseModel):
    project_id: str

@app.get("/api/projects")
def list_projects():
    projects = []
    for p in PROJECT_CATALOG:
        full_path = os.path.join(BASE_DIR, p["file"])
        code = ""
        if os.path.exists(full_path):
            with open(full_path, "r", encoding="utf-8", errors="replace") as f:
                code = f.read()
        projects.append({
            **p,
            "current_code": code
        })
    return projects

@app.post("/api/heal")
def heal_project(req: HealRequest):
    orchestrator = AutoHealOrchestrator(cwd=BASE_DIR, max_attempts=5, auto_apply=True)
    result = orchestrator.heal_detailed(req.command)
    return result

@app.post("/api/reset")
def reset_project(req: ResetRequest):
    target = next((p for p in PROJECT_CATALOG if p["id"] == req.project_id), None)
    if not target:
        raise HTTPException(status_code=404, detail="Project not found")

    template_file = os.path.join(TEMPLATES_DIR, target["template"])
    dest_file = os.path.join(BASE_DIR, target["file"])

    if os.path.exists(template_file):
        shutil.copy2(template_file, dest_file)
        with open(dest_file, "r", encoding="utf-8", errors="replace") as f:
            new_code = f.read()
        return {"status": "reset", "project_id": req.project_id, "code": new_code}
    raise HTTPException(status_code=500, detail="Template file not found")

@app.get("/api/history")
def get_history():
    if os.path.exists(HISTORY_FILE):
        try:
            with open(HISTORY_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return []
    return []

# Serve Static Frontend Dashboard
STATIC_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "static")
if os.path.exists(STATIC_DIR):
    app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")

@app.get("/", include_in_schema=False)
def serve_root():
    index_file = os.path.join(STATIC_DIR, "index.html")
    if os.path.exists(index_file):
        return FileResponse(index_file)
    return {"message": "AI Code Healer Dashboard API"}

if __name__ == "__main__":
    import uvicorn
    print("Starting AI Code Healer Dashboard on http://localhost:8080")
    uvicorn.run(app, host="0.0.0.0", port=8080)
