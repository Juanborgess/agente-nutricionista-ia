import os
import sys
from dotenv import load_dotenv

# Carrega variáveis de ambiente
load_dotenv()

def test_infra():
    print("🔍 Iniciando Teste de Infraestrutura RAG...")
    
    # 1. Teste de Bibliotecas
    try:
        import lancedb
        import pypdf
        import openai
        print("✅ Bibliotecas (LanceDB, PyPDF, OpenAI) instaladas.")
    except ImportError as e:
        print(f"❌ ERRO: Biblioteca faltando: {e}")
        return

    # 2. Teste de API Key
    api_key = os.getenv("OPENAI_API_KEY")
    if api_key and api_key.startswith("sk-"):
        print("✅ API Key detectada.")
    else:
        print("❌ ERRO: API Key não encontrada ou inválida no arquivo .env")
        return

    # 3. Teste do Arquivo PDF
    pdf_path = os.path.join("backend", "data", "E-Book-TudoSobreNutrio.pdf")
    if os.path.exists(pdf_path):
        print(f"✅ Arquivo PDF encontrado: {pdf_path}")
    else:
        print(f"❌ ERRO: PDF não encontrado em {pdf_path}. Verifique a pasta backend/data.")
        return

    print("\n🚀 TUDO PRONTO PARA O CÓDIGO DO AGENTE!")

if __name__ == "__main__":
    test_infra()