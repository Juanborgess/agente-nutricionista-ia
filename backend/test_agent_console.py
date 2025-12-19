from agent import nutricionista_agent

print("🤖 Iniciando teste do NutriAgent...\n")

# 1. Teste de RAG (Busca no PDF)
print("--- TESTE 1: Pergunta Teórica (RAG) ---")
pergunta_teorica = "O que é refeed e quando devo fazer?"
response = nutricionista_agent.print_response(pergunta_teorica, stream=True)
print("\n---------------------------------------\n")

# 2. Teste de Tools (Cálculo)
print("--- TESTE 2: Pergunta Prática (Tools) ---")
pergunta_pratica = "Tenho 80kg. Quanto de água devo beber e quais meus macros para cutting?"
response = nutricionista_agent.print_response(pergunta_pratica, stream=True)
print("\n---------------------------------------\n")