
import requests

from schemas import EmailAnalysis
from prompts import SYSTEM_PROMPT, build_email_prompt


OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL = "qwen2.5:7b"


def classify_email(email_text: str) -> EmailAnalysis:

    if not email_text.strip():
        raise ValueError("Email content cannot be empty.")

    payload = {
        "model": MODEL,
        "messages": [
            {
                "role": "system",
                "content": SYSTEM_PROMPT
            },
            {
                "role": "user",
                "content": build_email_prompt(email_text)
            }
        ],
        "format": EmailAnalysis.model_json_schema(),
        "stream": False,
        "options": {
            "temperature": 0.2
        }
    }

    response = requests.post(
        OLLAMA_URL,
        json=payload,
        timeout=120
    )

    response.raise_for_status()

    ai_output = response.json()["message"]["content"]

    return EmailAnalysis.model_validate_json(ai_output)
