import requests

from app.prompts import SYSTEM_PROMPT, build_email_prompt
from app.providers.base import (
    LLMProvider,
    ProviderResponseError,
    ProviderUnavailableError,
)
from app.schema.email import EmailAnalysis, EmailInput


class OllamaProvider(LLMProvider):
    name = "ollama"
    model = "qwen2.5:7b"
    url = "http://localhost:11434/api/chat"

    def _send(self, email: EmailInput) -> EmailAnalysis:
        payload = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": build_email_prompt(email)},
            ],
            "format": EmailAnalysis.model_json_schema(),
            "stream": False,
            "options": {"temperature": 0.2},
        }

        try:
            response = requests.post(self.url, json=payload, timeout=300)
            response.raise_for_status()
            ai_output = response.json()["message"]["content"]
            return EmailAnalysis.model_validate_json(ai_output)
        except (requests.ConnectionError, requests.Timeout) as error:
            raise ProviderUnavailableError("ollama is unavailable") from error
        except requests.RequestException as error:
            raise ProviderResponseError("ollama request failed") from error
        except (ValueError, KeyError, TypeError) as error:
            raise ProviderResponseError("ollama returned an invalid answer") from error