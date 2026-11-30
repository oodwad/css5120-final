"""The output contract, as code. One review in, one validated record out.

Every field mirrors `codebook.md` §1 and §5. Nothing here is invented: if the
codebook does not define it, the model is not allowed to return it.

Validation is strict on purpose. A record that does not fit the contract has to
fail at the door, with a message the retry can act on, rather than travel into
`out/rows.csv` and be averaged into a metric nobody can reproduce.
"""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator

# codebook.md §1: five issue types plus `none`. `none` is the "no actionable
# issue" bucket, not a sixth issue type, so it never enters the five-category
# metrics - the evaluation code decides that, not this module.
Category = Literal[
    "stability",
    "usability",
    "function_content",
    "monetisation",
    "service_governance",
    "none",
]

MAX_EVIDENCE_WORDS = 25

# The row written when output cannot be parsed even after a retry. Deliberately
# NOT a valid `Extraction`, so it cannot be counted as a label by accident - it
# can only enter the file as an explicit failure.
PARSE_ERROR = "parse_error"


class Extraction(BaseModel):
    """One review's labels, exactly as codebook §5 specifies them."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    category: Category = Field(description="codebook §1: one of six values")
    severity: int = Field(ge=1, le=5, description="codebook §4 five-step ladder")
    confidence: float = Field(
        ge=0.0, le=1.0, description="the model's own self-report, not a gold field"
    )
    evidence: str = Field(
        min_length=1, description="verbatim quote from the review, <= 25 words"
    )
    is_new: None = Field(
        default=None,
        description="always null at extraction time; computed on Day 8 from version windows",
    )

    @field_validator("category", mode="before")
    @classmethod
    def _normalise_surface_form(cls, value: object) -> object:
        """Accept `Stability` or `function content`, never a synonym.

        Capitalisation and spacing are presentation; the value still has to be
        one of the six. An invented label such as `battery` fails in Literal, so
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
        words = text.split()
        if len(words) > MAX_EVIDENCE_WORDS:
            raise ValueError(
                f"evidence is {len(words)} words; the contract caps it at "
                f"{MAX_EVIDENCE_WORDS} - shorten the quote, do not paraphrase"
            )
        return text


def parse_error_record() -> dict:
    """The five-field row for an unrecoverable failure.

    The caller writes the reason into `logs/repair.log`; keeping it out of the
    row means `out/rows.csv` has exactly one column per contract field.
    """
    return {
        "category": PARSE_ERROR,
        "severity": None,
        "confidence": 0.0,
        "evidence": "",
        "is_new": None,
    }
