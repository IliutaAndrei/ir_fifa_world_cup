import json
from flask import Flask, render_template, request

from search import search

app = Flask(__name__, template_folder="../templates", static_folder="../static")


@app.route("/", methods=["GET", "POST"])
def index():
    query = ""
    results = []

    if request.method == "POST":
        query = request.form.get("query", "").strip()
        if query:
            results = search(query, top_k=10)
    with open("data/processed/doc_metadata.json", "r", encoding="utf-8") as f:
        total_docs = len(json.load(f))

    return render_template(
        "index.html",
        query=query,
        results=results,
        total_docs=total_docs
    )


if __name__ == "__main__":
    app.run(debug=True)