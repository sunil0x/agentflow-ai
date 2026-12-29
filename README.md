# agentflow-ai
An AI-powered email assistant built with Python, Ollama and LLMs for intelligent email classification, prioritization, summarization and reply suggestions.

## Run

From the `email-classifier` folder, with Ollama running:

```
uvicorn app.main:app --reload    # API, docs at http://127.0.0.1:8000/docs (needs PostgreSQL)
python main.py                   # CLI demo
python -m tests.test_emails      # accuracy test
```

## Layout

```
email-classifier/
├── main.py            CLI demo
├── tests/             accuracy test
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
