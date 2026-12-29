import openai

from app.config import GROQ_API_KEY, GROQ_MODEL, LLM_TIMEOUT
from app.prompts import SYSTEM_PROMPT, build_email_prompt
from app.providers.base import (
    LLMProvider,
    ProviderResponseError,
    ProviderUnavailableError,
)
from app.schema.email import EmailAnalysis, EmailInput


class GroqProvider(LLMProvider):
    name = "groq"
    model = GROQ_MODEL

    def __init__(self):
        if not GROQ_API_KEY:
            raise ValueError("GROQ_API_KEY is not set in .env")
        # Groq serves an OpenAI-compatible API, so the openai package works with it.
        self.client = openai.OpenAI(
            api_key=GROQ_API_KEY,
            base_url="https://api.groq.com/openai/v1",
        )

    def _send(self, email: EmailInput) -> EmailAnalysis:
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": build_email_prompt(email)},
                ],
                response_format={
                    "type": "json_schema",
                    "json_schema": {
                        "name": "email_analysis",
                        "schema": EmailAnalysis.model_json_schema(),
                    },
                },
                temperature=0.2,
                timeout=LLM_TIMEOUT or 60,  # seconds
            )
            ai_output = response.choices[0].message.content or ""
            return EmailAnalysis.model_validate_json(ai_output)
        except openai.APIConnectionError as error:
            raise ProviderUnavailableError("groq is unavailable") from error
        except openai.APIStatusError as error:
            if error.status_code == 429 or error.status_code >= 500:
                raise ProviderUnavailableError("groq is unavailable") from error
            raise ProviderResponseError("groq request failed") from error
        except (openai.APIError, ValueError, IndexError) as error:
            raise ProviderResponseError("groq returned an invalid answer") from error
