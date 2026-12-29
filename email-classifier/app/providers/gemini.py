from google import genai
from google.genai import interactions
# The SDK has no public import for these; google-genai is pinned in requirements.txt.
from google.genai import _interactions_errors as gemini_errors

from app.config import GEMINI_API_KEY, GEMINI_MODEL, LLM_TIMEOUT
from app.prompts import SYSTEM_PROMPT, build_email_prompt
from app.providers.base import (
    LLMProvider,
    ProviderResponseError,
    ProviderUnavailableError,
)
from app.schema.email import EmailAnalysis, EmailInput


class GeminiProvider(LLMProvider):
    name = "gemini"
    model = GEMINI_MODEL

    def __init__(self):
        if not GEMINI_API_KEY:
            raise ValueError("GEMINI_API_KEY is not set in .env")
        self.client = genai.Client(api_key=GEMINI_API_KEY)

    def _send(self, email: EmailInput) -> EmailAnalysis:
        try:
            interaction = self.client.interactions.create(
                model=self.model,
                system_instruction=SYSTEM_PROMPT,
                input=build_email_prompt(email),
                response_format={
                    "type": "text",
                    "mime_type": "application/json",
                    "schema": EmailAnalysis.model_json_schema(),
                },
                store=False,
                timeout=LLM_TIMEOUT or 60,  # seconds
            )
            # create() is also typed to return a stream, which only happens with stream=True
            if not isinstance(interaction, interactions.Interaction):
                raise ProviderResponseError("gemini returned an invalid answer")
            return EmailAnalysis.model_validate_json(interaction.output_text or "")
        except gemini_errors.APIConnectionError as error:
            raise ProviderUnavailableError("gemini is unavailable") from error
        except gemini_errors.APIStatusError as error:
            status = error.status_code or 0
            if status == 429 or status >= 500:
                raise ProviderUnavailableError("gemini is unavailable") from error
            raise ProviderResponseError("gemini request failed") from error
        except (gemini_errors.APIError, ValueError) as error:
            raise ProviderResponseError("gemini returned an invalid answer") from error