# agentflow-ai
An AI-powered email assistant built with Python, Ollama and LLMs for intelligent email classification, prioritization, summarization and reply suggestions.

▶ [Watch the demo video](https://drive.google.com/file/d/1e_XrFTfQo8u8sXmBuxT1F_Dt7hJD7_1h/view?usp=drive_link)

![Inbox with a classified email, its summary and a suggested reply](docs/screenshots/inbox.png)

| Overview | Review queue | AI providers |
| --- | --- | --- |
| ![Overview page](docs/screenshots/overview.png) | ![Review queue page](docs/screenshots/review.png) | ![AI providers page](docs/screenshots/providers.png) |

The screenshots show demo mode: the emails are made up, and the results come from Ollama (`qwen2.5:7b`).

## Demo mode

Try the dashboard without Gmail. After Setup and building the dashboard, with Ollama running, from `email-classifier`:

```
py demo.py            # then open http://localhost:8001/app
py demo.py reset      # start again from the beginning
```

The first start classifies 16 made-up emails, which takes a few minutes. Each sync then brings in one more, up to three. The demo uses its own database, `agentflow_demo`, so your own emails are not touched.

## Setup

You need Python 3.10 or newer, PostgreSQL, and either [Ollama](https://ollama.com) or a Gemini or Groq API key.

The commands use `py`, the Python launcher for Windows. On macOS/Linux, type `python3` to create the virtual environment, then `python`.

1. Clone the project, then create a virtual environment and install the packages:

   ```
   git clone https://github.com/sunil0x/agentflow-ai.git
   cd agentflow-ai
   py -m venv venv
   venv\Scripts\activate          # macOS/Linux: source venv/bin/activate
   py -m pip install -r requirements.txt
   ```

2. Copy `.env-example` to `.env`:

   ```
   copy .env-example .env         # macOS/Linux: cp .env-example .env
   ```

3. Create an empty PostgreSQL database (in pgAdmin, or `CREATE DATABASE agentflow;` in psql). Put its name, user, password, port and host (`localhost` for your own computer) in the `DB_*` lines of `.env`.

4. Set up one LLM:
   - Ollama: run `ollama pull qwen2.5:7b`.
   - Gemini or Groq: set `LLM_PROVIDER` and the matching API key in `.env`.

5. Optional: set `APP_API_KEY` in `.env` to protect the API. Send it in the `X-API-Key` header, or click **Authorize** on the docs page. To generate a key:

   ```
   py -c "import secrets; print(secrets.token_urlsafe(32))"
   ```

## Run

From the `email-classifier` folder (`cd email-classifier`), with the virtual environment active and Ollama running if you use it:

```
py -m app.database.migrate            # create or update the tables (run first, and after pulling changes)
py -m uvicorn app.main:app --reload   # start the API (needs PostgreSQL)
```

Open http://127.0.0.1:8000/docs. `GET /health` should answer `"database": "up"`.

Other commands, from the same folder:

```
py main.py                            # CLI demo
py -m tests.test_emails               # accuracy test
```

## Connect Gmail (optional)

The app asks for read-only access. It can't send, delete or change your mail. You can connect an account, view its latest emails and classify them on request or automatically.

Finish Setup and Run first. You need your own Google client: a Personal mode client only works for the account that created it.

1. Open the [Personal mode page](https://console.cloud.google.com/auth/overview/personal), signed in with the Gmail account you want to connect. Choose **Create a new project** if asked.
2. Set **Application type** to **Web application** and **Authorized redirect URI** to `http://localhost:8000/auth/google/callback`. Leave the AI-powered agent box unchecked, accept the terms and click **Continue**.
3. Copy the client ID and secret into `GOOGLE_CLIENT_ID` and `GOOGLE_CLIENT_SECRET` in `.env`. The secret is shown only once. Leave `GOOGLE_REDIRECT_URI` as it is.
4. Open the [Gmail API page](https://console.cloud.google.com/apis/library/gmail.googleapis.com), select the new project and click **Enable**.
5. Create an encryption key and put it in `TOKEN_ENCRYPTION_KEY`:

   ```
   py -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
   ```

6. Restart the server (**Ctrl+C**, then start it again). It reads `.env` only when it starts.
7. In the dashboard, open **Gmail Integration** and click **Connect Gmail**. Choose the same account and allow access.

   Without the dashboard: open http://127.0.0.1:8000/docs, click **Authorize** if you set `APP_API_KEY`, and run `GET /auth/google/login`. Open the returned `auth_url` (without the quotes) in your browser, choose the same account and allow access. The browser shows `"connected": true`.

   On Windows you can do this step from a second terminal instead, in `email-classifier` with the virtual environment active:

   ```powershell
   $key = py -c "from app.config import APP_API_KEY; print(APP_API_KEY)"
   $r = Invoke-RestMethod http://127.0.0.1:8000/auth/google/login -Headers @{ 'X-API-Key' = $key }
   Start-Process $r.auth_url
   ```

8. Check later with `GET /auth/google/status`.
9. Read your newest inbox emails with `GET /gmail/messages?limit=5` (1 to 20). They are shown only: not classified, not saved and not sent to an LLM.
10. Classify them with `POST /gmail/sync?limit=10` (1 to 50). Emails classified before are skipped, and the results appear in `GET /history`, newest received email first. Add `&provider=ollama` to choose the LLM.
11. To sync automatically, set `SYNC_INTERVAL_MINUTES=5` in `.env` and restart the server. It syncs when it starts and then every 5 minutes, using `LLM_PROVIDER`. The first run takes the newest 50 inbox emails. Later runs take everything that arrived since the last complete run, so nothing is missed while the server is off. The server terminal shows each run. The first run can take several minutes with a local model. Run only one server process.

Sync sends each new email to the LLM and saves it, including its text, in your database. For attachments, only the name, type and size are saved and shown to the LLM; the files stay in Gmail. With `gemini` or `groq`, the content goes to their servers. `POST /gmail/sync` only looks at the newest `limit` inbox emails; automatic sync picks up the rest.

The refresh token is saved encrypted in your database. **Disconnect** on the Gmail Integration page deletes it and removes the app's access. You can also do that in your [Google Account connections](https://myaccount.google.com/connections).

## Dashboard

A React web app for an overview of your inbox, and for reading, searching and correcting classified emails. You need [Node.js](https://nodejs.org) 22.12 or newer.

1. Build it from the project root (again after pulling changes):

   ```
   cd frontend
   npm install
   npm run build
   ```

2. Run the migration and restart the server (see Run).
3. Open http://localhost:8000/app and sign in with your `APP_API_KEY`. The browser keeps a 7-day session cookie, not the key. Without an `APP_API_KEY`, there is no sign-in.

Changing a category keeps the model's prediction next to yours. Reclassifying with Gemini or Groq sends the email to their servers, and the dashboard says so before you confirm.

The Settings pages change the default provider, automatic sync, the review limit and the Gmail connection. Values saved there are stored in the database and replace `LLM_PROVIDER`, `SYNC_INTERVAL_MINUTES` and `REVIEW_THRESHOLD` from `.env`. They apply without a restart. API keys stay in `.env`.

To work on the frontend, keep the server running and use `npm run dev` in `frontend`, then open http://localhost:5173/app/.

## Run with Docker (optional)

Docker runs the app and the dashboard, so you don't need Python or Node.js. PostgreSQL and Ollama stay on your computer. You need Docker Desktop, a filled-in `.env` and an existing database (Setup steps 2 to 5).

```
docker compose up -d --build     # build and start; repeat after changing code
docker compose logs -f           # see the logs
docker compose down              # stop
```

Open http://localhost:8000/app. Stop any server you started by hand first: both use port 8000.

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
py -m pip install -r requirements-dev.txt    # from the project root
cd email-classifier
py -m pytest
```

These tests fake the database and the LLM, so they need no PostgreSQL, Ollama or API keys. `py -m tests.test_emails` is separate: it measures real model accuracy.

## Errors and logs

| Status | Meaning |
| --- | --- |
| 400 | Gmail sign-in was cancelled or expired |
| 401 | Missing or wrong API key |
| 409 | Gmail is not connected or must be connected again, or a sync is already running |
| 422 | Invalid input |
| 502 | The LLM or Google rejected the request or returned an unusable answer |
| 503 | The LLM, Gmail or database is unavailable, or Gmail is not configured |
| 500 | Unexpected error |

Logs go to the server terminal. They record status, timing and result labels, not email content.

## Common problems

| Problem | Fix |
| --- | --- |
| `APP_API_KEY must be at least 32 characters` | Use a longer key, or leave it empty. |
| `/health` says `database unavailable` | Start PostgreSQL and check the `DB_*` values. |
| `Fatal error in launcher` | The project folder moved after `venv` was created. Delete `venv` and repeat Setup step 1 from `py -m venv venv`. |
| Google: `Error 403: access_denied` | Your client is in an External project in Testing mode. Use a Personal mode client, or add your address under **Audience → Test users** (you then sign in again every 7 days). |
| Google: `Error 403: client_user_mismatch` | Sign in with the account that created the Google project. |
| Google: `Error 400: redirect_uri_mismatch` | The redirect URI in Google must exactly match `GOOGLE_REDIRECT_URI`. |
| `Field required` at `/auth/google/callback` | Don't open that address yourself. Start from `GET /auth/google/login`. |
| `/app` says `Not Found` | Build the dashboard, then restart the server. |

## Layout

```
frontend/src/
├── api/               calls to the backend
├── components/        shared buttons, badges, dialogs
├── layout/            sidebar and top bar
├── inbox/             email list, details, reclassify dialog
└── pages/             one file per page

email-classifier/
├── main.py            CLI demo
├── tests/             unit and API tests, accuracy test
└── app/
    ├── main.py        FastAPI app
    ├── config.py      settings from .env
    ├── prompts.py     LLM prompts
    ├── api/           HTTP routes
    ├── services/      classification, review and Gmail logic
    ├── providers/     LLM providers
    ├── database/      PostgreSQL access
    └── schema/        Pydantic models
```
