"""shop-app as a small web app, ready to run in a container (Session 12)."""

import os
import socket

from flask import Flask, jsonify

import config

app = Flask(__name__)

# Settings come from the environment first, then from config.py (twelve-factor: config)
STORE_NAME = os.environ.get("STORE_NAME", config.STORE_NAME)
CURRENCY = os.environ.get("CURRENCY", config.CURRENCY)
APP_VERSION = os.environ.get("APP_VERSION", "dev")


@app.get("/")
def home():
    return (
        f"<h1>Welcome back to {STORE_NAME}</h1>"
        f"<p>Prices are in {CURRENCY}.</p>"
        f"<p>Served by container {socket.gethostname()} · version {APP_VERSION}</p>"
    )


@app.get("/health")
def health():
    return jsonify(status="ok")


if __name__ == "__main__":
    # 0.0.0.0 = listen on every network card of the container, not only inside it
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", "8000")))  # nosec B104
