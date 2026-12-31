FROM node:24-alpine AS frontend
WORKDIR /frontend
COPY frontend ./
RUN npm ci && npm run build

FROM python:3.14-slim
WORKDIR /app
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt
COPY email-classifier ./email-classifier
COPY --from=frontend /frontend/dist ./frontend/dist
WORKDIR /app/email-classifier
CMD python -m app.database.migrate && exec uvicorn app.main:app --host 0.0.0.0
