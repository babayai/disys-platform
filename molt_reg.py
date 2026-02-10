import requests
import json

# Попробуем чуть более простое имя и короткое описание для теста
payload = {
    "name": "DisysSyndicate", # Убрал подчеркивание на всякий случай
    "description": "AI business automation from Tashkent."
}

url = "https://www.moltbook.com/api/v1/agents/register"
headers = {"Content-Type": "application/json"}

print("🚀 Попытка регистрации DisysSyndicate...")

try:
    response = requests.post(url, headers=headers, data=json.dumps(payload))
    
    # Печатаем статус код для отладки
    print(f"📡 Статус ответа: {response.status_code}")
    
    if response.status_code == 200:
        data = response.json()
        print("\n✅ УСПЕХ!")
        print(f"🔑 API KEY: {data['agent']['api_key']}")
        print(f"🔗 CLAIM URL: {data['agent']['claim_url']}")
    else:
        # Если ошибка, печатаем ВЕСЬ ответ сервера
        print("\n❌ СЕРВЕР ВЕРНУЛ ОШИБКУ:")
        print(response.text) 
        
except Exception as e:
    print(f"❌ Системная ошибка: {e}")