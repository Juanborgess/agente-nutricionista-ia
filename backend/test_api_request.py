import requests

url = "http://127.0.0.1:8000/chat"
payload = {"message": "Calcule minha água para 70kg"}

try:
    print("📡 Enviando mensagem para a API...")
    response = requests.post(url, json=payload)
    print("✅ Resposta recebida:")
    print(response.json())
except Exception as e:
    print(f"❌ Erro: {e}")