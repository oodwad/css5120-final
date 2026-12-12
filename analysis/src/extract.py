"""Label one review. Codebook in, one validated record out.

The prompt is not written twice. It is `codebook.md` §1-§5, read at call time and
sent verbatim, preceded by one line naming the task - without that line a
codebook arrives as reference material rather than as an instruction.

    .venv\\Scripts\\python.exe -m src.extract --review-id 10_41

Token and latency counters live in `Stats` so the batch run on Day 3 can report
cost instead of estimating it.
"""

from __future__ import annotations

import argparse
import json
import os
import pathlib
import re
import sys
import time
from dataclasses import dataclass, field

import pandas as pd
from dotenv import load_dotenv
from openai import OpenAI
from pydantic import ValidationError

try:  # imported as `src.extract` from the repo root
    from .schema import Extraction, verbatim_problem
except ImportError:  # run as a plain script: `python src/extract.py`
    from schema import Extraction, verbatim_problem

ROOT = pathlib.Path(__file__).resolve().parents[2]
CODEBOOK = ROOT / "codebook" / "codebook.md"
DATA = ROOT / "data" / "sample" / "spotify.csv"

# §1-§5: the label space, the six categories, the nine rules, the severity ladder
# and the output contract. §0 (who reads this) and §6 (limitations) stay out.
FIRST_SECTION, LAST_SECTION = "## 1.", "## 6."

TASK_LINE = "Label the review below using this codebook. Return exactly one json object."


@dataclass
class Stats:
    """Token and time counters for one run; the batch script reports these."""

    calls: int = 0
    prompt_tokens: int = 0
    completion_tokens: int = 0
    cache_hit_tokens: int = 0
    cache_reported: bool = False
    seconds: float = 0.0
    retries: int = 0
    retry_reasons: list[str] = field(default_factory=list)
    penalties: list[str] = field(default_factory=list)
    model: str = ""
    failures: list[str] = field(default_factory=list)

    def add_usage(self, usage) -> None:
        if usage is None:
            return
        self.prompt_tokens += getattr(usage, "prompt_tokens", 0) or 0
        self.completion_tokens += getattr(usage, "completion_tokens", 0) or 0
        # Cache hits decide the price (a tenth of a miss), so a cost figure is
        # only real when the served API reports them. Absent is not zero.
        hit = getattr(usage, "prompt_cache_hit_tokens", None)
        if hit is not None:
            self.cache_hit_tokens += int(hit)
            self.cache_reported = True


class ExtractionError(RuntimeError):
    """The model produced nothing valid, even after the retry."""


def load_system_prompt(codebook_path: pathlib.Path = CODEBOOK) -> str:
    """The task line plus codebook §1-§5, byte for byte.

    Sections are found by the line that *starts* with the heading, not by
    `str.find`: `### 6. none` is a subsection of §2 and contains `## 6.` as a
    substring, which silently cut the prompt off in the middle of the taxonomy.
    """
    lines = pathlib.Path(codebook_path).read_text(encoding="utf-8").splitlines()

    def heading_at(prefix: str) -> int:
        return next((i for i, line in enumerate(lines) if line.startswith(prefix)), -1)

    start, end = heading_at(FIRST_SECTION), heading_at(LAST_SECTION)
    if start == -1 or end == -1 or end <= start:
        raise RuntimeError(
            f"{codebook_path} has no {FIRST_SECTION!r} / {LAST_SECTION!r} headings; "
            "the prompt is assembled from them"
        )
    return f"{TASK_LINE}\n\n" + "\n".join(lines[start:end]).strip()


def build_user_message(content: str, score: int | None = None) -> str:
    """The review, plus the one piece of context the human coder also has.

    The star rating is shown because the annotator sees it too - hiding it would
    hand the model an advantage the human never had, and R3 already says the
    rating does not decide the label. A `None` score (a corpus with no ratings)
    simply omits that line. Version and thumbs-up count are withheld: `is_new` is
    computed later from version windows, so the model must not be able to reason
    about it here.
    """
    if score is None:
        return f"Review:\n{content.strip()}"
    return f"Star rating given by the reviewer: {score} / 5.\nReview:\n{content.strip()}"


def parse_json_object(raw: str) -> dict | None:
    """Pull one JSON object out of a messy reply.

    The warm-up's `extract_json`, plus the two shapes a JSON-mode model still
    produces: a fenced block, and an object with a sentence around it. Returns
    None when no object can be read, so the caller retries instead of inventing
    a label.
    """
    if not raw:
        return None
    text = raw.strip()
    fenced = re.search(r"```(?:json)?\s*(.*?)```", text, re.S)
    if fenced:
        text = fenced.group(1).strip()
    start, end = text.find("{"), text.rfind("}")
    if start == -1 or end <= start:
        return None
    try:
        obj = json.loads(text[start : end + 1])
    except json.JSONDecodeError:
        return None
    return obj if isinstance(obj, dict) else None


def describe_errors(exc: ValidationError) -> str:
    """One line per rejected field, phrased so the model can fix it."""
    parts = []
    for error in exc.errors():
        where = ".".join(str(p) for p in error["loc"]) or "(object)"
        parts.append(f"{where}: {error['msg']}")
    return "; ".join(parts)


def build_client() -> OpenAI:
    load_dotenv(ROOT / ".env")
    key = os.getenv("DEEPSEEK_API_KEY", "").strip()
    if not key:
        raise RuntimeError(f"no DEEPSEEK_API_KEY in {ROOT / '.env'}")
    base_url = os.getenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com").strip()
    return OpenAI(api_key=key, base_url=base_url, timeout=90)


def extract_one(
    content: str,
    score: int | None = None,
    *,
    client: OpenAI | None = None,
    model: str | None = None,
    retries: int = 1,
    stats: Stats | None = None,
    system_prompt: str | None = None,
) -> Extraction:
    """Label one review, retrying once with the reason for the rejection.

    A retry quotes why the record was rejected - a bad label, a missing key, a
    quote that does not appear in the review. Re-asking without it would just
    resample the same failure. A quote problem that survives the retry keeps the
    record and caps its confidence (R9), because the category is still usable.

    `system_prompt` replaces the codebook-derived prompt, and exists for the
    ablation in `eval/ablation.py`, which swaps the instructions and keeps this
    loop. The corpus run never passes it: the shipped labels come from the
    codebook, read at call time.
    """
    if not str(content).strip():
        raise ValueError("empty review text")

    client = client or build_client()
    model = model or os.getenv("DEEPSEEK_MODEL", "deepseek-chat").strip() or "deepseek-chat"
    stats = stats if stats is not None else Stats()

    messages = [
        {"role": "system", "content": system_prompt or load_system_prompt()},
        {"role": "user", "content": build_user_message(content, score)},
    ]
    problem = ""
    fallback: Extraction | None = None

    for attempt in range(retries + 1):
        started = time.perf_counter()
        response = client.chat.completions.create(
            model=model,
            temperature=0,
            response_format={"type": "json_object"},
            messages=messages,
        )
        stats.seconds += time.perf_counter() - started
        stats.calls += 1
        stats.add_usage(getattr(response, "usage", None))
        stats.model = stats.model or (getattr(response, "model", "") or "")

        choice = response.choices[0]
        raw = choice.message.content or ""

        if choice.finish_reason == "length":
            problem = "the reply was cut off before the object closed"
        else:
            obj = parse_json_object(raw)
            if obj is None:
                problem = f"no json object in the reply: {raw[:160]!r}"
            else:
                try:
                    candidate = Extraction.model_validate(obj)
                except ValidationError as exc:
                    problem = describe_errors(exc)
                else:
                    missing = verbatim_problem(candidate.evidence, content)
                    if missing is None:
                        return candidate
                    # Only the quotation is wrong, so the record stays usable:
                    # R9 caps its confidence instead of discarding the label.
                    fallback = candidate
                    problem = (
                        f"the evidence is not in the review: {missing!r} - "
                        "copy an exact span, do not reword it"
                    )

        if attempt < retries:
            stats.retries += 1
            stats.retry_reasons.append(problem)
            messages = messages + [
                {"role": "assistant", "content": raw},
                {
                    "role": "user",
                    "content": (
                        f"That reply was rejected: {problem}. "
                        "Return one corrected json object and nothing else."
                    ),
                },
            ]

    if fallback is not None:
        stats.penalties.append(f"{problem} | confidence capped at 0.4")
        return fallback.model_copy(update={"confidence": min(fallback.confidence, 0.4)})

    stats.failures.append(problem)
    raise ExtractionError(f"{problem} (after {retries + 1} attempt(s))")


def load_review(review_id: str, data_path: pathlib.Path = DATA) -> tuple[str, int]:
    frame = pd.read_csv(data_path)
    hit = frame.loc[frame["review_id"].astype(str) == str(review_id)]
    if hit.empty:
        raise SystemExit(f"review {review_id!r} is not in {data_path}")
    row = hit.iloc[0]
    return str(row["content"]), int(row["score"])


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "--review-id",
        default="10_41",
        help="row in data/spotify.csv (default: 10_41, a one-line crash review)",
    )
    parser.add_argument("--data", default=str(DATA), help="CSV holding the reviews")
    parser.add_argument(
        "--retries", type=int, default=1, help="extra attempts after a rejected record"
    )
    args = parser.parse_args(argv)

    content, score = load_review(args.review_id, pathlib.Path(args.data))
    print(f"[review] {args.review_id}  {score}star  {len(content)} chars")
    print(f"[text]   {content[:160]}{'...' if len(content) > 160 else ''}")

    stats = Stats()
    try:
        record = extract_one(content, score, retries=args.retries, stats=stats)
    except ExtractionError as exc:
        print(f"[FAIL]   {exc}")
        return 1

    print(f"[record] {json.dumps(record.model_dump(), ensure_ascii=False)}")
    print(
        f"[stats]  {stats.calls} call(s), {stats.retries} retry, "
        f"in={stats.prompt_tokens} out={stats.completion_tokens}, "
        f"{stats.seconds:.1f}s, served as {stats.model}"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
