"""HTTP layer: validates input and serves the API and the page."""
import os
from flask import Flask, jsonify, request
from search import load, search

MAX_QUERY, PAGE = 100, 20
app = Flask(__name__, static_folder="static", static_url_path="/static")
COMPANIES = load()

@app.get("/")
def home():
    return app.send_static_file("index.html")

@app.get("/api/filters")
def filters():
    values = {k: sorted({c[k] for c in COMPANIES}) for k in ("state", "status")}
    return jsonify(**values, total=len(COMPANIES))

@app.get("/api/search")
def api_search():
    q = " ".join(request.args.get("q", "").split())
    if len(q) > MAX_QUERY:
        return jsonify(error=f"That search is too long. Use {MAX_QUERY} characters or fewer."), 400
    if q and sum(ch.isascii() and ch.isalnum() for ch in q) < 2:
        return jsonify(error="Type at least 2 English letters or numbers."), 400
    offset = max(request.args.get("offset", 0, type=int), 0)
    results, hidden, near = search(
        COMPANIES, q, request.args.get("state", ""), request.args.get("status", ""))
    return jsonify(results=results[offset:offset + PAGE], total=len(results),
                   hidden_by_filters=hidden, suggestions=near)

@app.after_request
def secure(response):
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    return response

if __name__ == "__main__":
    app.run(debug=os.getenv("FLASK_DEBUG") == "1")
