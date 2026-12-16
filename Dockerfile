# Session 12: the first Dockerfile for shop-app.
# It works, but it is not optimised yet: Session 13 makes it small, fast to rebuild and safe.

# Start from an image that already has Python 3.12 (on Debian Linux)
FROM python:3.12

# All following commands run in /app inside the image
WORKDIR /app

# Copy everything from the build context (this folder) into /app
COPY . .

# Install the packages the app needs, inside the image
RUN pip install -r requirements.txt

# A setting the app reads (it can be changed when the container starts)
ENV APP_VERSION=1.1

# Documentation: the app listens on port 8000
EXPOSE 8000

# The command every container of this image runs
CMD ["python", "web.py"]
