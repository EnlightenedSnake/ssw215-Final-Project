import os
from typing import Iterable

from dotenv import load_dotenv
from pydantic import BaseModel
from openai import (
    APIConnectionError,
    APITimeoutError,
    OpenAI,
    RateLimitError,
)


load_dotenv()


class ChessMoveResponse(BaseModel):
    piece_to_move: str
    position_moved_to: str
    explaination: str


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


def generate_ai_move(chesspositions: Iterable[Iterable[str]]) -> str:
    if client is None:
        raise AIUnavailableError("The AI provider is not configured.")

    pieces = [piece for position in chesspositions for piece in position]
    prompt = (
        "Choose the best chess move for the position. "
        "A move must use one existing piece and move it to a valid a1-h8 square. "
        "The board is represented by piece shorthand; for example, Kg4 means a king on g4 "
        "and the 12 lists contain white pieces first, then black pieces. "
        f"Existing pieces: {', '.join(pieces)}"
    )

    try:
        completion = client.beta.chat.completions.parse(
            model="gpt-4o-mini",
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are a concise chess move analyst. Return the strongest legal "
                        "move supported by the supplied position."
                    ),
                },
                {"role": "user", "content": prompt},
            ],
            response_format=ChessMoveResponse,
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
    if not isinstance(result, ChessMoveResponse):
        raise AIMalformedResponseError("The AI provider returned malformed text.")

    if result.piece_to_move not in pieces:
        raise AIMalformedResponseError("The AI response did not use an existing piece.")

    valid_squares = {f"{file}{rank}" for file in "abcdefgh" for rank in "12345678"}
    if result.position_moved_to not in valid_squares:
        raise AIMalformedResponseError("The AI response contained an invalid destination.")

    return (
        f"Move {result.piece_to_move} to {result.position_moved_to}. "
        f"{result.explaination}"
    )
