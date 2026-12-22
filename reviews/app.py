"""reviews: a small service with its own code, its own image and its own data."""

import os
import sqlite3

from flask import Flask, jsonify, request

app = Flask(__name__)

# The service owns its data: a SQLite file in its own volume, not a table in MySQL
DB_FILE = os.environ.get("REVIEWS_DB", "/data/reviews.db")


def connect():
    connection = sqlite3.connect(DB_FILE)
    connection.row_factory = sqlite3.Row
    connection.execute(
        "CREATE TABLE IF NOT EXISTS reviews ("
        " id INTEGER PRIMARY KEY AUTOINCREMENT,"
        " product TEXT NOT NULL, stars INTEGER NOT NULL, text TEXT NOT NULL)"
    )
    return connection


@app.get("/api/reviews")
def list_reviews():
    with connect() as connection:
        rows = connection.execute(
            "SELECT product, stars, text FROM reviews ORDER BY id DESC"
        ).fetchall()
    return jsonify([dict(row) for row in rows])


@app.post("/api/reviews")
def add_review():
    data = request.get_json(silent=True) or {}
    product = str(data.get("product", "")).strip()
    text = str(data.get("text", "")).strip()
    try:
        stars = int(data.get("stars", 0))
    except (TypeError, ValueError):
        stars = 0
    if not product or not text or not 1 <= stars <= 5:
        return jsonify(error="send product, text and stars from 1 to 5"), 400
    with connect() as connection:
        connection.execute(
            "INSERT INTO reviews (product, stars, text) VALUES (?, ?, ?)",
            (product, stars, text),
        )
    return jsonify(product=product, stars=stars, text=text), 201


@app.get("/health")
def health():
    return jsonify(status="ok", service="reviews")


if __name__ == "__main__":
    # The Dockerfile runs gunicorn; this is only for running it by hand
    app.run(
        host=os.environ.get("HOST", "127.0.0.1"),
        port=int(os.environ.get("PORT", "8001")),
    )
