"""Parses one amendment instruction into a typed operation, using the Lark grammar."""

from functools import cache
from pathlib import Path

from lark import Lark, Token, Transformer
from lark.exceptions import LarkError

GRAMMAR_VERSION = "v0"
GRAMMAR_DIR = Path(__file__).parent / "grammar"

# The grammar has finer labels than the operation types in the requirements.
OPERATION_TYPE = {
    "SUBSTITUTE": "substitute",
    "SUBSTITUTE_TEXT": "substitute",
    "SUBSTITUTE_ALL": "substitute",
    "INSERT_AFTER": "insert",
    "INSERT_INTO": "insert",
    "INSERT_TEXT_AFTER": "insert",
    "DELETE": "delete",
    "DELETE_TEXT": "delete",
    "RENUMBER": "renumber",
    "REPEAL": "repeal",
}


class ParseFailed(ValueError):
    """No grammar rule matches. The instruction must be flagged, not guessed."""


def _quoted(children) -> list[str]:
    return [
        str(child).strip('"“”')
        for child in children
        if isinstance(child, Token) and child.type == "QUOTED"
    ]


class ToOperation(Transformer):
    """Turns the parse tree into a plain dictionary."""

    def start(self, children):
        return children[0]

    def instruction(self, children):
        return children[0]

    def part(self, children):
        return str(children[0]).strip()

    def unit(self, children):
        return str(children[0]).strip()

    def target(self, children):
        return " / ".join(children)

    def location(self, children):
        return children[0]

    def pair(self, children):
        return _quoted(children)

    def substitute_prov(self, children):
        return {"op": "SUBSTITUTE", "target": children[0], "new_unit": children[1]}

    def substitute_words(self, children):
        everywhere = any(isinstance(c, Token) and c.type == "GLOBAL" for c in children)
        location = next(
            (c for c in children if isinstance(c, str) and not isinstance(c, Token)), None
        )
        return {
            "op": "SUBSTITUTE_ALL" if everywhere else "SUBSTITUTE_TEXT",
            "in": location,
            "pairs": [c for c in children if isinstance(c, list)],
        }

    def insert_words(self, children):
        location = next(
            (c for c in children if isinstance(c, str) and not isinstance(c, Token)), None
        )
        after, new_text = _quoted(children)
        return {"op": "INSERT_TEXT_AFTER", "in": location, "after": after, "text": new_text}

    def insert_after(self, children):
        return {"op": "INSERT_AFTER", "anchor": children[0], "new_unit": children[1]}

    def insert_into(self, children):
        return {"op": "INSERT_INTO", "parent": children[0], "new_unit": children[1]}

    def delete_prov(self, children):
        return {"op": "DELETE", "target": children[0]}

    def delete_words(self, children):
        return {"op": "DELETE_TEXT", "in": children[0], "text": _quoted(children)[0]}

    def renumber(self, children):
        return {"op": "RENUMBER", "from": children[0], "to": children[1]}

    def repeal(self, children):
        # The list of repealed Acts follows the instruction and is not parsed yet
        return {"op": "REPEAL"}


@cache
def load_grammar(version: str = GRAMMAR_VERSION) -> Lark:
    text = (GRAMMAR_DIR / f"{version}.lark").read_text(encoding="utf-8")
    return Lark(text, parser="earley")


def parse_instruction(text: str, version: str = GRAMMAR_VERSION) -> dict:
    try:
        return ToOperation().transform(load_grammar(version).parse(text))
    except LarkError as error:
        raise ParseFailed(str(error).splitlines()[0]) from error
