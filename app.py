import json
from pathlib import Path

from flask import Flask, jsonify, render_template, request
from flask_sqlalchemy import SQLAlchemy

from ai_service import (
    AIRefusalError,
    AIRateLimitError,
    AIMalformedResponseError,
    AITimeoutError,
    AIUnavailableError,
    generate_ai_move,
)


app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///chessconfig.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
db = SQLAlchemy(app)

DATABASE_PATH = Path(__file__).resolve().parent / "chessboards.json"


class ChessConfig(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    chesspositions = db.Column(db.JSON, nullable=False)
    airesponse = db.Column(db.Text, nullable=False)

    def to_dict(self):
        return {
            "id": self.id,
            "chesspositions": self.chesspositions,
            "airesponse": self.airesponse,
        }


projects_db = []


def all_chessconfigs():
    global projects_db
    projects_db = [
        chessconfig.to_dict()
        for chessconfig in db.session.query(ChessConfig)
        .order_by(ChessConfig.id)
        .all()
    ]
    return projects_db


def build_fen(chesspositions, color):
    piece_symbols = ["P", "N", "B", "R", "Q", "K", "p", "n", "b", "r", "q", "k"]
    board = [["" for _ in range(8)] for _ in range(8)]

    for piece_index, squares in enumerate(chesspositions):
        for square in squares:
            file_index = ord(square[0]) - ord("a")
            rank_index = 8 - int(square[1])
            if board[rank_index][file_index]:
                raise ValueError("Multiple pieces cannot occupy the same square.")
            board[rank_index][file_index] = piece_symbols[piece_index]

    fen_ranks = []
    for rank in board:
        fen_rank = ""
        empty_squares = 0
        for piece in rank:
            if piece:
                if empty_squares:
                    fen_rank += str(empty_squares)
                    empty_squares = 0
                fen_rank += piece
            else:
                empty_squares += 1
        if empty_squares:
            fen_rank += str(empty_squares)
        fen_ranks.append(fen_rank)

    active_color = "w" if color == "White" else "b"
    return f"{'/'.join(fen_ranks)} {active_color} - - 0 1"


def init_seed_data():
    if db.session.query(ChessConfig).first() is not None:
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
    return render_template(
        "index.html",
        projects_db=all_chessconfigs(),
    )

@app.route("/api/chessboards", methods=["GET"])
def get_chessboards():
    return jsonify(all_chessconfigs()), 200


@app.route("/api/chessboards", methods=["POST"])
def create_chessconfig():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": "Invalid request"}), 400
    if set(data) != {"chesspositions", "color"}:
        return jsonify({"error": "Invalid request"}), 400

    chesspositions = data.get("chesspositions")
    color = data.get("color")
    if color not in ("Black", "White"):
        return jsonify({"error": "Invalid move color"}), 400
    if (
        not isinstance(chesspositions, list)
        or len(chesspositions) != 12
        or not all(isinstance(position, list) for position in chesspositions)
    ):
        return jsonify({"error": "Invalid chess configuration"}), 400
    valid_square_ids = {
        f"{file}{rank}" for file in "abcdefgh" for rank in "12345678"
    }
    if not all(
        isinstance(square_id, str) and square_id in valid_square_ids
        for position in chesspositions
        for square_id in position
    ):
        return jsonify({"error": "Invalid chess configuration"}), 400

    try:
        fen = build_fen(chesspositions, color)
    except ValueError as error:
        return jsonify({"error": str(error)}), 400

    try:
        airesponse = generate_ai_move(chesspositions, color, fen)
    except AIRefusalError as error:
        return jsonify({"error": str(error)}), 422
    except AITimeoutError as error:
        return jsonify({"error": str(error)}), 504
    except AIRateLimitError as error:
        return jsonify({"error": str(error)}), 429
    except AIUnavailableError as error:
        return jsonify({"error": str(error)}), 503
    except AIMalformedResponseError as error:
        return jsonify({"error": str(error)}), 502

    chessconfig = ChessConfig(
        chesspositions=chesspositions,
        airesponse=airesponse,
    )
    db.session.add(chessconfig)
    try:
        db.session.commit()
    except Exception:
        db.session.rollback()
        return jsonify({"error": "Unable to create chess configuration"}), 400

    all_chessconfigs()
    return jsonify(chessconfig.to_dict()), 201


@app.errorhandler(404)
def handle_not_found(error):
    return jsonify({"error": "Not found"}), 404


@app.errorhandler(500)
def handle_internal_server_error(error):
    return jsonify({"error": "Internal server error"}), 500


with app.app_context():
    db.create_all()
    init_seed_data()


if __name__ == "__main__":
    app.run(debug=True)
