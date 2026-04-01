from fastapi import FastAPI, BackgroundTasks, Request
from fastapi.middleware.cors import CORSMiddleware
from backend.models.mr_model import MergeRequestPayload, AIAnalysisResult
from backend.services.ai_analyzer import run_analysis
import logging
from typing import List

app = FastAPI(title="AI MR Analyzer", description="Analisador de Qualidade de Código")

# Configurando CORS para o Frontend poder consumir a API (como estarão em portas diferentes localmente)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

logging.basicConfig(level=logging.INFO)

# Mock de um 'database' em memória para listar no frontend
db_mrs = []

@app.post("/webhook/pr")
async def handle_webhook(payload: MergeRequestPayload, background_tasks: BackgroundTasks):
    """
    Recebe um payload simplificado que imita o Github/GitLab.
    O webhook deve responder rápido, portanto a IA pode ser processada em background.
    Para o frontend, processaremos sincronicamente neste exemplo para fácil visualização.
    """
    logging.info(f"Recebido webhook para a branch {payload.branch_name} de {payload.author}")
    
    # Processa Análise via IA com Langchain
    analysis_result = run_analysis(payload)
    
    # Salvar no DB falso
    record = {
        "repository": payload.repository_name,
        "branch": payload.branch_name,
        "author": payload.author,
        "score": analysis_result.score,
        "status": analysis_result.status,
        "reasoning": analysis_result.reasoning,
        "feedback": [f.dict() for f in analysis_result.feedback_points]
    }
    db_mrs.insert(0, record) # Adiciona no topo
    
    return {"message": "Webhook processado via AI", "analysis": record}

@app.get("/api/reports")
async def get_reports():
    """
    Retorna os relatórios mais recentes para o Frontend Premium
    """
    return db_mrs
