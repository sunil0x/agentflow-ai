
import requests

url = "http://localhost:11434/api/chat"

payload = {
    "model": "qwen2.5:7b",
    "messages": [
        {
            "role": "system",
            "content": "You are a helpful AI assistant. Always respond in English."
        },
        {
            "role": "user",
            "content": "Explain what an AI agent is in two simple sentences."
        }
    ],
    "stream": False,
    "options": {
        "temperature": 0.2
    }
}

try:
    response = requests.post(url, json=payload, timeout=120)
    response.raise_for_status()

    result = response.json()
    print("\nAI Response:")
    print(result["message"]["content"])

except requests.exceptions.RequestException as e:
    print("Connection error:", e)
