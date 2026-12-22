"""shop-app web, Session 14: products from MySQL, reviews from the reviews service."""

import json
import os
import socket
import urllib.request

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
REVIEWS_URL = os.environ.get("REVIEWS_URL", "")  # e.g. http://reviews:8001

# A feature flag: the stock code ships switched off (Lab 40 switches it on)
SHOW_STOCK = os.environ.get("SHOW_STOCK", "off") == "on"

# Lab 39: change this line, then build version 3.1
TAGLINE = "Free delivery on orders over 200 ILS."

# Two fixed queries, so no SQL is ever built from a string
QUERY_WITH_STOCK = "SELECT name, price, stock FROM products ORDER BY id"
QUERY_WITHOUT_STOCK = "SELECT name, price FROM products ORDER BY id"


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
            cursor.execute(QUERY_WITH_STOCK if SHOW_STOCK else QUERY_WITHOUT_STOCK)
            return cursor.fetchall()


def get_reviews():
    """Ask the reviews service. If it is slow or down, return None: the shop works."""
    if not REVIEWS_URL.startswith(("http://", "https://")):
        return None
    url = f"{REVIEWS_URL}/api/reviews"
    try:
        # The URL comes from our own settings and is checked above, never from a user
        with urllib.request.urlopen(url, timeout=1) as response:  # nosec B310
            return json.load(response)
    except (OSError, ValueError):
        return None


def product_line(product):
    line = f"{product['name']}: {product['price']} {CURRENCY}"
    if SHOW_STOCK and product["stock"] <= 5:
        line += f" (only {product['stock']} left)"
    return f"<li>{line}</li>"


@app.get("/")
def home():
    page = (
        f"<h1>Welcome to {STORE_NAME}</h1>"
        f"<p>{TAGLINE}</p>"
        f"<p>Served by container {socket.gethostname()} · version {APP_VERSION}</p>"
    )
    try:
        products = get_products()
    except pymysql.MySQLError as error:
        return page + f"<p>Database error: {error.args[-1]}</p>", 503
    if products is None:
        page += "<p>No database configured (DB_HOST is not set).</p>"
    else:
        rows = "".join(product_line(p) for p in products)
        page += f"<h2>Products ({len(products)})</h2><ul>{rows}</ul>"

    reviews = get_reviews()
    if reviews is None:
        page += "<h2>Reviews</h2><p>Reviews are not available right now.</p>"
    else:
        items = "".join(
            f"<li>{r['stars']}/5 for {r['product']}: {r['text']}</li>" for r in reviews
        )
        page += f"<h2>Reviews ({len(reviews)})</h2><ul>{items}</ul>"
    return page


@app.get("/health")
def health():
    return jsonify(status="ok", version=APP_VERSION)


if __name__ == "__main__":
    # The Dockerfile runs gunicorn; this is only for running it by hand
    app.run(
        host=os.environ.get("HOST", "127.0.0.1"),
        port=int(os.environ.get("PORT", "8000")),
    )
