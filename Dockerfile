FROM python:3.13-slim
WORKDIR /srv
ENV PYTHONDONTWRITEBYTECODE=1 PATH="/srv/venv/bin:$PATH"
COPY requirements.txt .
RUN python -m venv venv && pip install --no-cache-dir -r requirements.txt
COPY app app
COPY scripts scripts
COPY migrations migrations
COPY alembic.ini .
USER 1000
CMD ["sh", "-c", "alembic upgrade head && python -m scripts.create_admin && exec uvicorn app.main:app --host 0.0.0.0"]
