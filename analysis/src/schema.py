"""The output contract, as code. One review in, one validated record out.

Every field mirrors `codebook.md` §1 and §5. Nothing here is invented: if the
codebook does not define it, the model is not allowed to return it.

Validation is strict on purpose. A record that does not fit the contract has to
fail at the door, with a message the retry can act on, rather than travel into
`data/sample/rows.csv` and be averaged into a metric nobody can reproduce.
"""

from __future__ import annotations

import re
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator

# codebook.md §1: four issue types plus `none`. `none` is the "no actionable
# issue" bucket, not a fifth issue type, so it never enters the four-category
# metrics - the evaluation code decides that, not this module.
Category = Literal[
    "stability",
    "product_experience",
    "monetisation",
    "service_governance",
    "none",
]

# The quote is stored as the model wrote it. R9's 25-word figure is a target for
# the model's choice (one sentence, not a paragraph), not a rule this module
# enforces by cutting: length is a display problem, handled where the quote is
# shown. Only the ellipsis matters here, because R9 lets `...` join fragments.
_ELLIPSIS = re.compile(r"\.{3,}|\u2026")

# The row written when output cannot be parsed even after a retry. Deliberately
# NOT a valid `Extraction`, so it cannot be counted as a label by accident - it
# can only enter the file as an explicit failure.
PARSE_ERROR = "parse_error"


def _flat(text: str) -> str:
    """Lower-case and collapse whitespace: only what survives a copy stays."""
    return " ".join(text.lower().split())


def verbatim_problem(evidence: str, content: str) -> str | None:
    """The first piece of a quote that is not in the review, or None if all are.

    R9 allows `...` to join fragments and allows truncation, so the quote is cut
    on ellipses and every piece has to appear in the review (case and spacing
    aside). This is what catches a "quote" the model tidied up: rewriting `thr`
    as `the` stops the fragment from being found.
    """
    review = _flat(content)
    for piece in _ELLIPSIS.split(evidence):
        needle = _flat(piece).strip(" .,;:!?\"'“”‘’()[]")
        if needle and needle not in review:
            return piece.strip()
    return None


class Extraction(BaseModel):
    """One review's labels, exactly as codebook §5 specifies them."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    category: Category = Field(description="codebook §1: one of five values")
    severity: int = Field(ge=1, le=5, description="codebook §4 five-step ladder")
    confidence: float = Field(
        ge=0.0, le=1.0, description="the model's own self-report, not a gold field"
    )
    evidence: str = Field(
        min_length=1, description="verbatim quote from the review, one sentence"
    )
    is_new: None = Field(
        default=None,
        description="always null at extraction time; computed from version windows, never by the model",
    )

    @field_validator("category", mode="before")
    @classmethod
    def _normalise_surface_form(cls, value: object) -> object:
        """Accept `Stability` or `function content`, never a synonym.

        Capitalisation and spacing are presentation; the value still has to be
        one of the five. An invented label such as `battery` fails in Literal, so
        a wrong label cannot enter the corpus by being spelled differently.
        """
        if not isinstance(value, str):
            return value
        return value.strip().lower().replace(" ", "_").replace("-", "_")

    @field_validator("evidence")
    @classmethod
    def _quote_is_a_quote(cls, value: str) -> str:
        text = value.strip()
        if not text:
            raise ValueError("evidence is blank; it must be a verbatim quote")
        return text


def parse_error_record() -> dict:
    """The five-field row for an unrecoverable failure.

    The caller writes the reason into `logs/repair.log`; keeping it out of the
    row means `data/sample/rows.csv` has exactly one column per contract field.
    """
    return {
        "category": PARSE_ERROR,
        "severity": None,
        "confidence": 0.0,
        "evidence": "",
        "is_new": None,
    }
