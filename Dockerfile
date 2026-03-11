FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

WORKDIR /app

RUN apt-get update && apt-get install -y libpq-dev gcc && rm -rf /var/lib/apt/lists/*
RUN pip install --no-cache-dir pipenv

COPY Pipfile Pipfile.lock ./

RUN pipenv install --system --deploy

COPY src/ ./src/
COPY data/ ./data/
COPY static/ ./static/

EXPOSE 8000

CMD ["sh", "-c", "python -m src.utils.init_db && uvicorn src.api.main:app --host 0.0.0.0 --port 8000"]
