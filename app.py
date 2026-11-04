import json
from pathlib import Path

from flask import Flask, jsonify, render_template, request
from flask_sqlalchemy import SQLAlchemy


app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///chessconfig.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
db = SQLAlchemy(app)

DATABASE_PATH = Path(__file__).resolve().parent / "chessboards.json"


class ChessConfig(db.Model):
    id = db.Column(db.Integer, primary_key=True, default=1)
    chesspositions = db.Column(db.JSON, nullable=False)
    airesponse = db.Column(db.Text, nullable=False)

    def to_dict(self):
        return {
            "id": self.id,
            "chesspositions": self.chesspositions,
            "airesponse": self.airesponse,
        }


projects_db = []


def refresh_projects_db():
    projects_db.clear()
    projects_db.extend(
        chessconfig.to_dict()
        for chessconfig in db.session.execute(
            db.select(ChessConfig).order_by(ChessConfig.id)
        ).scalars()
    )


def init_seed_data():
    if db.session.execute(db.select(ChessConfig)).first() is not None:
        return

    if not DATABASE_PATH.exists() or DATABASE_PATH.stat().st_size == 0:
        return

    with DATABASE_PATH.open("r", encoding="utf-8") as database:
        seed_data = json.load(database)

    for chessconfig_data in seed_data:
        db.session.add(
            ChessConfig(
                id=chessconfig_data["id"],
                chesspositions=chessconfig_data["chesspositions"],
                airesponse=chessconfig_data.get("airesponse", ""),
            )
        )
    try:
        db.session.commit()
    except Exception:
        db.session.rollback()


@app.route("/")
def index():
    chessconfigs = db.session.execute(
        db.select(ChessConfig).order_by(ChessConfig.id)
    ).scalars()
    return render_template(
        "index.html",
        projects_db=[chessconfig.to_dict() for chessconfig in chessconfigs],
    )


@app.route("/api/pastchessboards")
def pastchessboards():
    return jsonify([
        chessconfig.to_dict()
        for chessconfig in db.session.execute(
            db.select(ChessConfig).order_by(ChessConfig.id)
        ).scalars()
    ])


@app.route("/api/chessboards", methods=["GET"])
def get_chessboards():
    return jsonify([
        chessconfig.to_dict()
        for chessconfig in db.session.execute(
            db.select(ChessConfig).order_by(ChessConfig.id)
        ).scalars()
    ]), 200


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

    highest_id = db.session.execute(
        db.select(db.func.max(ChessConfig.id))
    ).scalar()
    next_id = (highest_id or 0) + 1
    chessconfig = ChessConfig(
        id=next_id,
        chesspositions=chesspositions,
        airesponse="",
    )
    db.session.add(chessconfig)
    try:
        db.session.commit()
    except Exception:
        db.session.rollback()
        return jsonify({"error": "Unable to create chess configuration"}), 400

    refresh_projects_db()
    return jsonify(chessconfig.to_dict()), 201


with app.app_context():
    db.create_all()
    init_seed_data()
    refresh_projects_db()


if __name__ == "__main__":
    app.run(debug=True)
