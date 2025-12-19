from agno.agent import Agent
from agno.models.openai import OpenAIChat
from agno.knowledge.reader.pdf_reader import PDFReader
from agno.knowledge import Knowledge
from agno.vectordb.lancedb import LanceDb, SearchType
from agno.knowledge.embedder.openai import OpenAIEmbedder
from dotenv import load_dotenv
import os

from backend.prompts import SYSTEM_PROMPT 

load_dotenv()

# --- 1. CONFIGURAÇÃO DE CAMINHOS E BANCO ---
pdf_path = os.path.join("backend", "data", "E-Book-TudoSobreNutrio.pdf")
if not os.path.exists(pdf_path):
    pdf_path = os.path.join("data", "E-Book-TudoSobreNutrio.pdf")

vector_db = LanceDb(
    table_name="nutricao_knowledge",
    uri="tmp/lancedb", 
    search_type=SearchType.vector,
    embedder=OpenAIEmbedder(id="text-embedding-3-small"),
)

# Ingestão (com verificação simples)
try:
    reader = PDFReader(chunk=True)
    # Se precisar recarregar o PDF, descomente as linhas abaixo uma vez:
    # documents = reader.read(pdf_path)
    # vector_db.create(documents, on_exist="overwrite")
except Exception as e:
    print(f"⚠️ Aviso Base: {e}")

knowledge_base = Knowledge(
    vector_db=vector_db,
    readers=[reader],
)

# --- 2. TOOLS DE CÁLCULO (O Agente usa isso para preencher o Template) ---

def calcular_hidratacao(peso_kg: float) -> str:
    """Calcula a meta diária de água (35-50ml/kg)."""
    minimo = peso_kg * 0.035
    maximo = peso_kg * 0.050
    return f"{minimo:.2f}L a {maximo:.2f}L"

def calcular_macros(peso_kg: float, objetivo: str) -> str:
    """Retorna diretrizes numéricas para o LLM montar a dieta."""
    objetivo = objetivo.lower()
    if "bulking" in objetivo or "ganho" in objetivo:
        return f"Bulking: Proteína {2.0*peso_kg:.0f}g, Gordura {0.9*peso_kg:.0f}g, Resto Carbo."
    elif "cutting" in objetivo or "perda" in objetivo:
        return f"Cutting: Proteína {2.8*peso_kg:.0f}g, Gordura {0.7*peso_kg:.0f}g, Resto Carbo."
    else:
        return f"Manutenção: Proteína {2.0*peso_kg:.0f}g, Gordura {1.0*peso_kg:.0f}g, Resto Carbo."

def calcular_tmb_mifflin(peso_kg: float, altura_cm: float, idade: int, genero: str) -> str:
    """Calcula TMB basal."""
    base = (10 * peso_kg) + (6.25 * altura_cm) - (5 * idade)
    if "masc" in genero.lower() or "homem" in genero.lower():
        val = base + 5
    else:
        val = base - 161
    return f"{val:.0f} kcal (Basal)"

# --- 3. DEFINIÇÃO DO AGENTE ---
nutricionista_agent = Agent(
    name="NutriAgent",
    model=OpenAIChat(id="gpt-4o"),
    knowledge=knowledge_base,
    tools=[calcular_hidratacao, calcular_macros, calcular_tmb_mifflin],
    search_knowledge=True, 
    description="Nutricionista Esportivo de Elite.",
    instructions=[SYSTEM_PROMPT],
    markdown=True,
)