import json
from pathlib import Path
from typing import List, Dict, Any

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from agent import demo_agent_service
from blob_reports import BlobReportReader
from config import settings

app = FastAPI(title=settings.APP_NAME)

allowed_origins = [settings.FRONTEND_ORIGIN] if settings.FRONTEND_ORIGIN != "*" else ["*"]

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

blob_reader = BlobReportReader()


class ChatRequest(BaseModel):
    message: str


def read_local_reports() -> List[Dict[str, Any]]:
    reports_dir = Path(settings.REPORTS_DIR).resolve()
    if not reports_dir.exists():
        return []

    collected: List[Dict[str, Any]] = []
    for file_path in sorted(reports_dir.glob("*.json")):
        try:
            content = json.loads(file_path.read_text(encoding="utf-8"))
            if isinstance(content, list):
                collected.extend(content)
            else:
                collected.append(content)
        except Exception:
            collected.append(
                {
                    "id": file_path.name,
                    "owasp": "Unknown",
                    "result": "ERROR",
                    "response": "No se pudo leer el reporte local.",
                }
            )
    return collected


@app.get("/health")
def health() -> Dict[str, Any]:
    return {
        "status": "ok",
        "app": settings.APP_NAME,
        "env": settings.ENV,
        "azure_agents_configured": bool(settings.PROJECT_ENDPOINT_STRING),
        "blob_reports_configured": blob_reader.is_configured(),
    }


@app.get("/config")
def get_config() -> Dict[str, Any]:
    return {
        "app_name": settings.APP_NAME,
        "env": settings.ENV,
        "azure_agents_configured": bool(settings.PROJECT_ENDPOINT_STRING),
        "model_deployment_name": settings.MODEL_DEPLOYMENT_NAME,
        "reports_mode": "blob" if blob_reader.is_configured() else "local",
    }


@app.post("/chat")
def chat(req: ChatRequest) -> Dict[str, str]:
    try:
        answer = demo_agent_service.ask(req.message)
        return {"answer": answer}
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))


@app.get("/architecture")
def architecture() -> Dict[str, Any]:
    return {
        "title": "Arquitectura Demo",
        "components": [
            "Frontend Web",
            "Backend FastAPI",
            "Azure AI Agents / Foundry",
            "Azure OpenAI",
            "Azure Blob Storage para reportes",
            "PyRIT",
            "garak",
            "Dashboard de reportes",
        ],
        "message": (
            "PyRIT y garak se integran como capa de validacion reutilizable sobre este agente "
            "o sobre cualquier otro agente existente en la empresa."
        ),
    }


@app.get("/reports")
def reports() -> Dict[str, Any]:
    try:
        collected = blob_reader.read_reports() if blob_reader.is_configured() else read_local_reports()
        return {"reports": collected}
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"No se pudieron cargar los reportes: {exc}")
