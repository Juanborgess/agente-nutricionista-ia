import sys

try:
    import agno
    from agno.agent import Agent
    print("✅ SUCESSO: Framework Agno importado corretamente.")
    print(f"📍 Python rodando em: {sys.executable}")
except ImportError as e:
    print(f"❌ ERRO: Não foi possível importar o Agno. Detalhe: {e}")