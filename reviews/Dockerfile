# Session 14, Lab 38: the reviews service has its own image, built the Session 13 way.
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir --require-hashes --only-binary=:all: -r requirements.txt

# /data holds the SQLite file; the user app must own it before the volume is mounted
RUN useradd --create-home --uid 10001 app && mkdir /data && chown app /data

COPY app.py .

USER app
EXPOSE 8001
CMD ["gunicorn", "--bind", "0.0.0.0:8001", "--workers", "2", "--access-logfile", "-", "app:app"]
