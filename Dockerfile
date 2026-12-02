FROM python:3.12-slim-bookworm
WORKDIR /code
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
RUN pip install --no-cache-dir poetry==2.2.1
COPY poetry.lock pyproject.toml ./
RUN poetry config virtualenvs.create false && poetry install --only main --no-root --no-interaction
COPY pro_platform ./
COPY prestart.sh ./
RUN chmod +x prestart.sh
ENTRYPOINT ["./prestart.sh"]
CMD ["gunicorn", "pro_platform.wsgi:application", "--bind", "0.0.0.0:8000"]
