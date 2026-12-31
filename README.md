# agentflow-ai
An AI-powered email assistant built with Python, Ollama and LLMs for intelligent email classification, prioritization, summarization and reply suggestions.

## Setup

You need Python 3.10 or newer, PostgreSQL, and either [Ollama](https://ollama.com) or a Gemini or Groq API key.

The commands use `py`, the Python launcher for Windows. On macOS/Linux, type `python3` to create the virtual environment, then `python`.

1. Clone the project, then create a virtual environment and install the packages:

   ```
   git clone https://github.com/sunil0x/agentflow-ai.git
   cd agentflow-ai
   py -m venv venv
   venv\Scripts\activate          # macOS/Linux: source venv/bin/activate
   pip install -r requirements.txt
   ```

2. Copy `.env-example` to `.env`:

   ```
   copy .env-example .env         # macOS/Linux: cp .env-example .env
   ```

3. Create an empty PostgreSQL database (in pgAdmin, or `CREATE DATABASE agentflow;` in psql). Put its name, user, password and port in the `DB_*` lines of `.env`.

4. Set up one LLM:
   - Ollama: run `ollama pull qwen2.5:7b`.
   - Gemini or Groq: set `LLM_PROVIDER` and the matching API key in `.env`.

5. Optional: set `APP_API_KEY` in `.env` to protect the API. Send it in the `X-API-Key` header, or click **Authorize** on the docs page. To generate a key:

   ```
   py -c "import secrets; print(secrets.token_urlsafe(32))"
   ```

## Connect Gmail (optional)

The app asks for read-only access. It can't send, delete or change your mail. Reading new emails is not built yet; this step only connects the account.

1. Create your own Google project in [Personal mode](https://console.cloud.google.com/auth/overview/personal) and enable the Gmail API in it.
2. Create a **Web application** OAuth client with the redirect URI `http://localhost:8000/auth/google/callback`.
3. Put the client ID and secret in the `GOOGLE_*` lines of `.env`.
4. Create an encryption key and put it in `TOKEN_ENCRYPTION_KEY`:

   ```
   py -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
   ```

5. Run the migration and start the server (see Run). On the docs page, call `GET /auth/google/login`, open the returned `auth_url` in your browser and allow access.
6. Check with `GET /auth/google/status`.

The refresh token is saved encrypted in your database. To remove the app's access, use your [Google Account connections](https://myaccount.google.com/connections).

## Run

From the `email-classifier` folder (`cd email-classifier`), with the virtual environment active and Ollama running if you use it:

```
py -m app.database.migrate       # create or update the tables (run after pulling changes)
py -m uvicorn app.main:app --reload   # API, docs at http://127.0.0.1:8000/docs (needs PostgreSQL)
py main.py                       # CLI demo
py -m tests.test_emails          # accuracy test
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
py -m pytest
```

These tests fake the database and the LLM, so they need no PostgreSQL, Ollama or API keys. `py -m tests.test_emails` is separate: it measures real model accuracy.

## Errors and logs

| Status | Meaning |
| --- | --- |
| 400 | Gmail sign-in was cancelled or expired |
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
