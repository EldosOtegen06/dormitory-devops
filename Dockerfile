FROM python:3.12.11-slim-bookworm

WORKDIR /app

ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

RUN useradd --create-home appuser

COPY --chown=appuser:appuser app.py .

COPY --chown=appuser:appuser templates/ templates/
COPY --chown=appuser:appuser tests/ tests/
USER appuser

EXPOSE 5000

CMD ["python", "app.py"]
