from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware
from agno.agent import Agent
from agno.models.openai import OpenAIChat
from backend.prompts import SYSTEM_PROMPT
from backend.agent import knowledge_base, calcular_hidratacao, calcular_macros, calcular_tmb_mifflin
import backend.db as db
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse 
from fastapi import Response
import os

db.init_db()

app = FastAPI(title="NutriAgent API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class ChatRequest(BaseModel):
    message: str
    session_id: str


@app.post("/chat")
async def chat_endpoint(request: ChatRequest):
    try:
        session_id = request.session_id
        user_msg = request.message
        
        title = f"Consulta: {user_msg[:20]}..." 
        db.create_session(session_id, title)
        
        db.save_message(session_id, "user", user_msg)
        
        history_text, _ = db.get_chat_history(session_id)
        
        agent = Agent(
            name="NutriAgent",
            model=OpenAIChat(id="gpt-4o"),
            knowledge=knowledge_base,
            tools=[calcular_hidratacao, calcular_macros, calcular_tmb_mifflin],
            search_knowledge=True, 
            description="Nutricionista Esportivo de Elite.",
            instructions=[SYSTEM_PROMPT],
            markdown=True,
        )

        full_prompt = f"""
        {SYSTEM_PROMPT}

        --- HISTÓRICO DA CONSULTA ---
        {history_text}
        -----------------------------
        
        NOVA MENSAGEM DO PACIENTE:
        {user_msg}
        """
        
        print(f"📩 Processando para {session_id}...")
        response = agent.run(full_prompt, stream=False)
        resposta_texto = response.content
        
        db.save_message(session_id, "ai", resposta_texto)
        
        return {"response": resposta_texto}

    except Exception as e:
        print(f"❌ Erro na API: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.delete("/sessions/{session_id}")
def delete_session_endpoint(session_id: str):
    try:
        db.delete_session(session_id)
        return {"status": "deleted", "id": session_id}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/serviceworker.js")
async def empty_sw():
    return Response(content="", media_type="application/javascript")

@app.get("/sessions")
def get_sessions():
    """Retorna a lista de consultas anteriores."""
    return db.get_all_sessions()

@app.get("/history/{session_id}")
def get_history(session_id: str):
    """Retorna as mensagens de uma consulta específica."""
    _, messages = db.get_chat_history(session_id)
    return messages


app.mount("/static", StaticFiles(directory="frontend"), name="static")

@app.get("/")
async def read_index():
    return FileResponse('frontend/index.html')