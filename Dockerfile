# shop-app's image: small, fast to rebuild and safe.
FROM python:3.12-slim

# No .pyc files, and logs go out at once (twelve-factor: logs are a stream)
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

# Dependencies first: rebuilt only when the locked requirements change
COPY requirements-docker.txt .
RUN pip install --no-cache-dir --require-hashes --only-binary=:all: -r requirements-docker.txt

# Never run as root
RUN useradd --create-home --uid 10001 app

# Then only the code the app needs
COPY web.py config.py ./

# The version is given at build time: docker build --build-arg APP_VERSION=2.0
ARG APP_VERSION=dev
ENV APP_VERSION=$APP_VERSION

USER app
EXPOSE 8000
# A production server instead of Flask's development server
CMD ["gunicorn", "--bind", "0.0.0.0:8000", "--workers", "2", "--access-logfile", "-", "web:app"]
