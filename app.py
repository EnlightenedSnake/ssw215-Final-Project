import json
from pathlib import Path

from flask import Flask, jsonify, render_template, request


app = Flask(__name__)

DATABASE_PATH = Path(__file__).resolve().parent / "chessboards.json"


def load_chessboards():
    if not DATABASE_PATH.exists():
        return []
    if DATABASE_PATH.stat().st_size == 0:
        return []
    with DATABASE_PATH.open("r", encoding="utf-8") as database:
        return json.load(database)


def save_chessboards(chessboards):
    with DATABASE_PATH.open("w", encoding="utf-8") as database:
        json.dump(chessboards, database, indent=2)


projects_db = load_chessboards()


@app.route("/")
def index():
    return render_template("index.html", projects_db=projects_db)


@app.route("/api/pastchessboards")
def pastchessboards():
    return jsonify(projects_db)


@app.route("/api/chessboards", methods=["POST"])
def create_chessconfig():
    data = request.get_json()
    if not isinstance(data, dict):
        return jsonify({"error": "Invalid request"}), 400

    chesspositions = data.get("chesspositions")
    airesponse = data.get("airesponse")
    if (
        not isinstance(chesspositions, list)
        or len(chesspositions) != 12
        or not all(isinstance(position, list) for position in chesspositions)
        or not isinstance(airesponse, str)
    ):
        return jsonify({"error": "Invalid chess configuration"}), 400

    next_id = max((project["id"] for project in projects_db), default=0) + 1
    new_chessconfig = {
        "id": next_id,
        "chesspositions": chesspositions,
        "airesponse": "",
    }
    projects_db.append(new_chessconfig)
    save_chessboards(projects_db)
    return jsonify(new_chessconfig), 201


if __name__ == "__main__":
    app.run(debug=True)
