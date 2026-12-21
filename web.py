"""shop-app web, Session 13: reads its products from MySQL when DB_HOST is set."""

import os
import socket

import pymysql
from flask import Flask, jsonify
from flask_wtf.csrf import CSRFProtect

import config

app = Flask(__name__)
csrf = CSRFProtect(app)

# Every setting comes from the environment (twelve-factor: config)
STORE_NAME = os.environ.get("STORE_NAME", config.STORE_NAME)
CURRENCY = os.environ.get("CURRENCY", config.CURRENCY)
APP_VERSION = os.environ.get("APP_VERSION", "dev")
DB_HOST = os.environ.get("DB_HOST")  # the database's name on the Docker network


def get_products():
    """Return the products from the database, or None when there is no database."""
    if not DB_HOST:
        return None
    connection = pymysql.connect(
        host=DB_HOST,
        user=os.environ["DB_USER"],
        password=os.environ["DB_PASSWORD"],
        database=os.environ["DB_NAME"],
        cursorclass=pymysql.cursors.DictCursor,
        connect_timeout=3,
    )
    with connection:
        with connection.cursor() as cursor:
            cursor.execute("SELECT name, price FROM products ORDER BY id")
            return cursor.fetchall()


@app.get("/")
def home():
    page = (
        f"<h1>Welcome to {STORE_NAME}</h1>"
        f"<p>Served by container {socket.gethostname()} · version {APP_VERSION}</p>"
    )
    try:
        products = get_products()
    except pymysql.MySQLError as error:
        return page + f"<p>Database error: {error.args[-1]}</p>", 503
    if products is None:
        return page + "<p>No database configured (DB_HOST is not set).</p>"
    rows = "".join(f"<li>{p['name']}: {p['price']} {CURRENCY}</li>" for p in products)
    return page + f"<h2>Products ({len(products)})</h2><ul>{rows}</ul>"


@app.get("/health")
def health():
    return jsonify(status="ok")


if __name__ == "__main__":
    # The Dockerfile sets HOST=0.0.0.0 so the app is reachable from outside
    app.run(
        host=os.environ.get("HOST", "127.0.0.1"),
        port=int(os.environ.get("PORT", "8000")),
    )
