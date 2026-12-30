# agentflow-ai
An AI-powered email assistant built with Python, Ollama and LLMs for intelligent email classification, prioritization, summarization and reply suggestions.

## Run

From the `email-classifier` folder, with Ollama running:

```
python -m app.database.migrate   # create or update the tables (run after pulling changes)
uvicorn app.main:app --reload    # API, docs at http://127.0.0.1:8000/docs (needs PostgreSQL)
python main.py                   # CLI demo
python -m tests.test_emails      # accuracy test
```

## Choose the LLM

The API uses Ollama by default. To use Gemini or Groq, set `LLM_PROVIDER` and the matching key in `.env`, then restart the server:

```
LLM_PROVIDER=gemini    # ollama, gemini or groq
GEMINI_API_KEY=your-key
GROQ_API_KEY=your-key
```

Gemini and Groq send email content to their own servers. The CLI demo and accuracy test always use Ollama.

To pick a provider for one request, use `POST /classify?provider=groq` (`ollama`, `gemini` or `groq`). Without it, `LLM_PROVIDER` is used.

Optional settings (timeout, model names, review threshold, log level) are listed in [.env-example](.env-example). The server refuses to start if a value is invalid.

## Test

```
pip install -r requirements-dev.txt    # from the project root
cd email-classifier
pytest
```

These tests fake the database and the LLM, so they need no PostgreSQL, Ollama or API keys. `python -m tests.test_emails` is separate: it measures real model accuracy.

## Errors and logs

| Status | Meaning |
| --- | --- |
| 422 | Invalid input |
| 502 | The LLM rejected the request or returned an unusable answer |
| 503 | The LLM or database is unavailable |
| 500 | Unexpected error |

Logs go to the server terminal. They record status, timing and result labels, not email content.

## Layout

```
email-classifier/
├── main.py            CLI demo
├── tests/             unit and API tests, accuracy test
└── app/
    ├── main.py        FastAPI app
    ├── config.py      settings from .env
    ├── prompts.py     LLM prompts
    ├── api/           HTTP routes
    ├── services/      classification and review logic
    ├── providers/     LLM providers
    ├── database/      PostgreSQL access
    └── schema/        Pydantic models
```
