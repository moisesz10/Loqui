FROM python:3.12-slim

WORKDIR /app

RUN useradd --create-home --shell /bin/bash appuser

COPY pyproject.toml uv.lock* /app/
RUN pip install --no-cache-dir --upgrade pip && pip install --no-cache-dir .

COPY --chown=appuser:appuser app /app/app
RUN mkdir -p /app/uploads && chown -R appuser:appuser /app/uploads && chmod 700 /app/uploads

USER appuser

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
