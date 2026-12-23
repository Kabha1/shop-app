"""shop-app web, Homework 14: products from Redis or MySQL, reviews from a service."""

import json
import os
import socket
import urllib.request

import pymysql
import redis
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

# The cache layer: Redis keeps the products for a few seconds (no value = no cache)
REDIS_HOST = os.environ.get("REDIS_HOST")  # e.g. "cache"
CACHE_SECONDS = int(os.environ.get("CACHE_SECONDS", "30"))
cache = (
    redis.Redis(host=REDIS_HOST, port=6379, socket_timeout=0.5) if REDIS_HOST else None
)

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


def get_products_cached():
    """Ask the cache first; on a miss, ask MySQL and keep the answer for CACHE_SECONDS.

    Returns (products, source). The cache is optional: if Redis is down, go to MySQL.
    """
    if cache is not None:
        try:
            cached = cache.get("products")
            if cached is not None:
                return json.loads(cached), "cache"
        except redis.RedisError:
            pass
    products = get_products()
    if cache is not None and products is not None:
        try:
            cache.set("products", json.dumps(products, default=str), ex=CACHE_SECONDS)
        except redis.RedisError:
            pass
    return products, "database"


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
        products, source = get_products_cached()
    except pymysql.MySQLError as error:
        return page + f"<p>Database error: {error.args[-1]}</p>", 503
    if products is None:
        page += "<p>No database configured (DB_HOST is not set).</p>"
    else:
        rows = "".join(product_line(p) for p in products)
        page += f"<h2>Products ({len(products)})</h2><ul>{rows}</ul>"
        page += f"<p>Products from the {source}.</p>"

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
