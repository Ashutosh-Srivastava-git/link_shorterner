import json
import os
import random
import string

from flask import Flask, render_template, request, redirect, jsonify

app = Flask(__name__)

DATA_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "links.json")

CODE_LENGTH = 6
CODE_ALPHABET = string.ascii_letters + string.digits


def load_links():
    if not os.path.exists(DATA_FILE):
        return {}
    with open(DATA_FILE, "r") as f:
        try:
            return json.load(f)
        except json.JSONDecodeError:
            return {}


def save_links(links):
    with open(DATA_FILE, "w") as f:
        json.dump(links, f, indent=2)


def generate_unique_code(existing_links):
    while True:
        code = "".join(random.choices(CODE_ALPHABET, k=CODE_LENGTH))
        if code not in existing_links:
            return code


def is_valid_url(url):
    if not url:
        return False
    url = url.strip()
    return url.startswith("http://") or url.startswith("https://")


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/shorten", methods=["POST"])
def shorten():
    original_url = request.form.get("url", "").strip()

    if not is_valid_url(original_url):
        return render_template(
            "index.html",
            error="Please enter a valid URL that starts with http:// or https://",
            submitted_url=original_url,
        )

    links = load_links()
    code = generate_unique_code(links)

    links[code] = {"original_url": original_url, "clicks": 0}
    save_links(links)

    short_url = request.host_url.rstrip("/") + "/s/" + code
    return render_template("index.html", short_url=short_url, code=code)


@app.route("/s/<code>")
def redirect_short(code):
    links = load_links()

    if code not in links:
        return render_template("404.html", code=code), 404

    links[code]["clicks"] += 1
    save_links(links)

    return redirect(links[code]["original_url"])


@app.route("/dashboard")
def dashboard():
    links = load_links()
    return render_template("dashboard.html", links=links)


@app.route("/api/links")
def api_links():
    return jsonify(load_links())


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=True)