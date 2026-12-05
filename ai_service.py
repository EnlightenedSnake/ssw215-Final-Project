import os
from typing import Iterable, Literal

from dotenv import load_dotenv
from pydantic import create_model
from openai import (
    APIConnectionError,
    APITimeoutError,
    OpenAI,
    RateLimitError,
)


load_dotenv()


class AIServiceError(Exception):
    pass


class AIRefusalError(AIServiceError):
    pass


class AITimeoutError(AIServiceError):
    pass


class AIRateLimitError(AIServiceError):
    pass


class AIUnavailableError(AIServiceError):
    pass


class AIMalformedResponseError(AIServiceError):
    pass


api_key = os.getenv("OPENAI_API_KEY")
client = OpenAI(api_key=api_key) if api_key else None


def generate_ai_move(chesspositions: Iterable[Iterable[str]], color: str, fen: str) -> str:
    if client is None:
        raise AIUnavailableError("The AI provider is not configured.")

    piece_types = ["Pawn", "Knight", "Bishop", "Rook", "Queen", "King"]
    piece_letters = ["P", "N", "B", "R", "Q", "K"]
    pieces = []
    piece_descriptions = []
    for index, position in enumerate(chesspositions):
        if index < 6:
            piece_color = "White"
        else:
            piece_color = "Black"
        piece_type = piece_types[index % 6]
        for square in position:
            shorthand = f"{piece_letters[index % 6]}{square}"
            pieces.append(shorthand)
            piece_descriptions.append(
                f"{piece_color} {piece_type} on {square}"
            )

    if not pieces:
        raise AIMalformedResponseError("The chess position does not contain any pieces.")

    own_pieces = [
        description
        for description in piece_descriptions
        if description.startswith(color)
    ]
    own_shorthands = [
        pieces[index]
        for index, description in enumerate(piece_descriptions)
        if description.startswith(color)
    ]
    if not own_pieces:
        raise AIMalformedResponseError(
            f"The chess position does not contain a {color.lower()} piece."
        )

    valid_squares = {f"{file}{rank}" for file in "abcdefgh" for rank in "12345678"}
    piece_type = Literal.__getitem__(tuple(own_shorthands))
    square_type = Literal.__getitem__(tuple(sorted(valid_squares)))
    chess_move_response = create_model(
        "ChessMoveResponse",
        piece_to_move=(piece_type, ...),
        position_moved_to=(square_type, ...),
        explaination=(str, ...),
    )
    prompt = (
        f"It is {color}'s move. Choose the strongest legal move for {color} only. "
        "Return a piece to move from the existing pieces of that color, and return a legal "
        "destination square in a1-h8. Apply normal chess movement, cannot-move-through rules, "
        "pawn direction and promotion constraints, castling constraints, and captures. "
        "Never make a move that leaves your own king in check. If your king is "
        "currently in check, the move must legally resolve that check. Do not "
        "move a piece into the sight of an opposing piece for no reason other "
        "than to block a check. Do not choose a piece from the opposing "
        "color or a destination occupied by the same color. Use the supplied "
        "FEN as the authoritative board layout and side-to-move; do not reconstruct "
        "the board from the piece list. Its castling and en-passant fields are '-' "
        "because no move history is provided; do not assume either right is available. "
        "Position format: [Color] [Piece Type] on [Chess square]. "
        f"FEN: {fen}. Pieces: {', '.join(piece_descriptions)}."
    )

    try:
        completion = client.beta.chat.completions.parse(
            model="gpt-4o-mini",
            messages=[
                {
                    "role": "system",
                    "content": (
                        "Act as a careful chess analyst. Evaluate the full position for the specified "
                        "side to move. Consider checks, captures, threats, king safety, and material "
                        "before choosing a move. Recommend only a move you believe is legal, and "
                        "briefly explain the main reason it is preferable."
                    ),
                },
                {"role": "user", "content": prompt},
            ],
            response_format=chess_move_response,
            temperature=0.1,
        )
    except APITimeoutError as error:
        raise AITimeoutError("The AI service timed out.") from error
    except RateLimitError as error:
        raise AIRateLimitError("The AI service is rate-limited.") from error
    except APIConnectionError as error:
        raise AIUnavailableError("The AI provider could not be reached.") from error
    except Exception as error:
        raise AIMalformedResponseError("The AI provider returned an invalid response.") from error

    message = completion.choices[0].message
    if getattr(message, "refusal", None):
        raise AIRefusalError("The AI provider refused the request.")

    result = getattr(message, "parsed", None)
    if not isinstance(result, chess_move_response):
        raise AIMalformedResponseError("The AI provider returned malformed text.")

    return (
        f"Move {result.piece_to_move} to {result.position_moved_to}. "
        f"{result.explaination}"
    )
