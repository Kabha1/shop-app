FROM python:3.12

WORKDIR /app

# Install only locked, hash-checked wheels
COPY requirements-docker.txt .
RUN pip install --no-cache-dir --require-hashes --only-binary=:all: -r requirements-docker.txt

# Copy only the files the app needs, not the whole folder
COPY web.py config.py ./

# Do not run as root
RUN useradd --create-home appuser
USER appuser

ARG APP_VERSION=dev
ENV APP_VERSION=$APP_VERSION HOST=0.0.0.0
EXPOSE 8000
CMD ["python", "web.py"]
