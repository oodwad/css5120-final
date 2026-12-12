"""Label the whole corpus, once, into one file a crash cannot corrupt.

`src/extract.py` labels one review; this module is the loop around it. It reads
`data/spotify.csv`, calls `extract_one` row by row, and appends every validated
record to `data/sample/rows.csv` - which then becomes the single source the app, the
evaluation and the aggregation all read. Nothing downstream recomputes it.

Three properties matter more than speed:

- **Append-only.** Rows are never rewritten. A resumed run reads the ids already
  in the file and appends only what is missing, so an interruption costs the
  remaining rows, not the whole corpus.
- **Run once.** `temperature=0` is not bit-stable; a second full run would put a
  second set of numbers in circulation. To start over, delete the file on purpose.
- **Failures are visible.** A review the model cannot label after the retry is
  written as `parse_error` and sent to `logs/repair.log` - counted, not dropped.
  A call error writes no row at all, so the next run retries that review.

    .venv\\Scripts\\python.exe -m src.run --limit 50     # the trial batch
    .venv\\Scripts\\python.exe -m src.run                # all 1,000
"""

from __future__ import annotations

import argparse
import csv
import os
import pathlib
import re
import sys
import time
from typing import get_args

import pandas as pd

try:  # imported as `src.run` from the repo root
    from .extract import ExtractionError, Stats, build_client, extract_one
    from .schema import PARSE_ERROR, Category, parse_error_record
except ImportError:  # run as a plain script: `python src/run.py`
    from extract import ExtractionError, Stats, build_client, extract_one
    from schema import PARSE_ERROR, Category, parse_error_record

ROOT = pathlib.Path(__file__).resolve().parents[2]
CORPUS = ROOT / "data" / "sample" / "spotify.csv"
CODEBOOK = ROOT / "codebook" / "codebook.md"
OUT = ROOT / "data" / "sample" / "rows.csv"
REPAIR_LOG = ROOT / "analysis" / "logs" / "repair.log"

# The corpus columns ride along with the labels: `content` is what the app quotes
# on drill-down, `RC_ver` is what the version windows need. The model never sees
# either through this file - it is handed the review text and the stars only.
COLUMNS = [
    "review_id",
    "content",
    "score",
    "RC_ver",
    "category",
    "severity",
    "confidence",
    "evidence",
    "is_new",
]

# Five in a row means the endpoint, not the reviews: stop rather than log the
# same connection error a thousand times.
MAX_CONSECUTIVE_ERRORS = 5

# USD per million tokens, standard hours (off-peak is half).
PRICE_HIT = 0.006
PRICE_MISS = 0.30
PRICE_OUT = 1.20


def codebook_version(path: pathlib.Path = CODEBOOK) -> str:
    """The version string in the codebook header, so a run can name its rules."""
    match = re.search(r"\*\*(v[\d.]+)\*\*", path.read_text(encoding="utf-8"))
    return match.group(1) if match else "unversioned"


def load_corpus(path: pathlib.Path = CORPUS) -> pd.DataFrame:
    """The unlabelled reviews. A file with human labels in it is refused."""
    frame = pd.read_csv(path)
    missing = {"review_id", "content", "score"} - set(frame.columns)
    if missing:
        raise SystemExit(f"{path} has no {sorted(missing)} column(s)")
    if "category" in frame.columns:
        raise SystemExit(
            f"{path} carries human labels; the model must never read them - "
            "point --data at the unlabelled corpus"
        )
    return frame


def done_ids(path: pathlib.Path = OUT) -> set[str]:
    """Ids already in the output, read back from the file itself."""
    if not path.exists() or path.stat().st_size == 0:
        return set()
    with path.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames != COLUMNS:
            raise SystemExit(
                f"{path} has columns {reader.fieldnames}, expected {COLUMNS}; "
                "delete it to start a fresh run"
            )
        return {row["review_id"] for row in reader}


def append_rows(rows: list[dict], path: pathlib.Path = OUT) -> None:
    """Write and flush, so a killed process leaves whole rows behind."""
    path.parent.mkdir(parents=True, exist_ok=True)
    fresh = not path.exists() or path.stat().st_size == 0
    with path.open("a", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=COLUMNS, extrasaction="raise")
        if fresh:
            writer.writeheader()
        for row in rows:
            writer.writerow(
                {key: "" if row[key] is None else row[key] for key in COLUMNS}
            )
        handle.flush()


def summarise(path: pathlib.Path = OUT) -> tuple[int, int]:
    """(rows, parse_error rows) in the output file."""
    if not path.exists() or path.stat().st_size == 0:
        return 0, 0
    with path.open(newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    return len(rows), sum(row["category"] == PARSE_ERROR for row in rows)


def _stamp() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%S")


def log_event(
    kind: str, review_id: str, detail: object, path: pathlib.Path = REPAIR_LOG
) -> None:
    """One line per event: a retry, a final failure, or a call error."""
    path.parent.mkdir(parents=True, exist_ok=True)
    clean = " ".join(str(detail).split())[:300]
    with path.open("a", encoding="utf-8") as handle:
        handle.write(f"{_stamp()} | {review_id} | {kind} | {clean}\n")


def log_note(text: str, path: pathlib.Path = REPAIR_LOG) -> None:
    """A run header or footer line, marked so it is never read as an event."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as handle:
        handle.write(f"# {_stamp()} {text}\n")


def cost_usd(stats: Stats) -> float:
    """Money spent, from counted tokens. A cache hit is a tenth of a miss."""
    hit = stats.cache_hit_tokens
    miss = max(stats.prompt_tokens - hit, 0)
    return (hit * PRICE_HIT + miss * PRICE_MISS + stats.completion_tokens * PRICE_OUT) / 1_000_000


def _clock(seconds: float) -> str:
    minutes, rest = divmod(int(seconds), 60)
    return f"{minutes}m{rest:02d}s"


def verify_output(path: pathlib.Path = OUT, frame: pd.DataFrame | None = None) -> int:
    """Check the finished file against the corpus and the contract."""
    if not path.exists():
        print(f"[verify] FAILED\n         - {path} does not exist")
        return 1
    with path.open(newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))

    ids = [row["review_id"] for row in rows]
    expected = [str(value) for value in frame["review_id"]] if frame is not None else ids
    labels = set(get_args(Category))
    problems: list[str] = []

    if len(rows) != len(expected):
        problems.append(f"{len(rows)} rows, the corpus has {len(expected)}")
    if len(set(ids)) != len(ids):
        problems.append(f"{len(ids) - len(set(ids))} duplicate review_id(s)")
    missing = sorted(set(expected) - set(ids))
    if missing:
        problems.append(f"{len(missing)} review(s) missing, e.g. {missing[:3]}")
    extra = sorted(set(ids) - set(expected))
    if extra:
        problems.append(f"{len(extra)} id(s) not in the corpus, e.g. {extra[:3]}")

    for row in rows:
        who = row["review_id"]
        if row["category"] not in labels | {PARSE_ERROR}:
            problems.append(f"{who}: category {row['category']!r}")
        elif row["category"] == PARSE_ERROR:
            if row["severity"] or row["evidence"]:
                problems.append(f"{who}: parse_error row carries labels")
        else:
            if row["severity"] not in {"1", "2", "3", "4", "5"}:
                problems.append(f"{who}: severity {row['severity']!r}")
            if not row["evidence"].strip():
                problems.append(f"{who}: blank evidence")
            if not 0.0 <= float(row["confidence"] or 0) <= 1.0:
                problems.append(f"{who}: confidence {row['confidence']!r}")
        if row["is_new"] != "":
            problems.append(f"{who}: is_new is {row['is_new']!r}, must be null")

    failures = sum(row["category"] == PARSE_ERROR for row in rows)
    if problems:
        print("[verify] FAILED")
        for item in problems[:12]:
            print(f"         - {item}")
        if len(problems) > 12:
            print(f"         ... and {len(problems) - 12} more")
        return 1
    print(
        f"[verify] ok: {len(rows)} rows, ids match the corpus, "
        f"{failures} {PARSE_ERROR}, is_new null everywhere"
    )
    return 0


def run(
    *,
    limit: int | None = None,
    data: pathlib.Path = CORPUS,
    out: pathlib.Path = OUT,
    log: pathlib.Path = REPAIR_LOG,
    retries: int = 1,
    verify: bool = True,
) -> int:
    frame = load_corpus(data)
    already = done_ids(out)
    pending = [
        row for row in frame.itertuples(index=False) if str(row.review_id) not in already
    ]
    if limit is not None:
        pending = pending[:limit]

    print(
        f"[corpus] {len(frame)} reviews in {data.name}; "
        f"{len(already)} already labelled, {len(pending)} to do now"
    )
    print(
        f"[rules]  codebook {codebook_version()}, model "
        f"{os.getenv('DEEPSEEK_MODEL', 'deepseek-chat')}, temperature 0"
    )
    if not pending:
        print("[batch]  nothing to do - every review is already in the file")
        return verify_output(out, frame) if verify else 0

    log_note(
        f"run start: {len(pending)} to do, {len(already)} done, "
        f"limit={limit if limit is not None else 'none'}, "
        f"codebook {codebook_version()}",
        log,
    )

    client = build_client()
    stats = Stats()
    labelled = rejected = call_errors = 0
    consecutive = 0
    started = time.perf_counter()

    for index, row in enumerate(pending, start=1):
        review_id = str(row.review_id)
        content = "" if pd.isna(row.content) else str(row.content)
        score = int(row.score) if pd.notna(row.score) else 0
        base = {
            "review_id": review_id,
            "content": content,
            "score": score,
            "RC_ver": getattr(row, "RC_ver", ""),
        }
        seen_reasons = len(stats.retry_reasons)
        seen_penalties = len(stats.penalties)
        attempt_started = time.perf_counter()
        event: tuple[str, object] | None = None

        try:
            record = extract_one(
                content, score, client=client, retries=retries, stats=stats
            )
        except (ExtractionError, ValueError) as exc:
            append_rows([{**base, **parse_error_record()}], out)
            rejected += 1
            consecutive = 0
            status = PARSE_ERROR
            event = (PARSE_ERROR, exc)
        except Exception as exc:  # noqa: BLE001 - the endpoint, not the review
            call_errors += 1
            consecutive += 1
            status = f"call_error({type(exc).__name__})"
            event = ("call_error", f"{type(exc).__name__}: {exc}")
        else:
            append_rows([{**base, **record.model_dump()}], out)
            labelled += 1
            consecutive = 0
            status = f"{record.category}/{record.severity}"

        # Retries first, then the outcome they led to: the other order reads as
        # "it failed, and then it retried".
        for reason in stats.retry_reasons[seen_reasons:]:
            log_event("retry", review_id, reason, log)
        for note in stats.penalties[seen_penalties:]:
            log_event("quote_not_verbatim", review_id, note, log)
        if event is not None:
            log_event(event[0], review_id, event[1], log)
        if len(stats.penalties) > seen_penalties and event is None:
            status = f"{status} !quote"

        elapsed = time.perf_counter() - started
        eta = (elapsed / index) * (len(pending) - index)
        print(
            f"[{index:>4}/{len(pending)}] {review_id:<8} {status:<26} "
            f"{time.perf_counter() - attempt_started:4.1f}s  eta {_clock(eta)}",
            flush=True,
        )

        if consecutive >= MAX_CONSECUTIVE_ERRORS:
            print(
                f"[stop]   {consecutive} call errors in a row - the endpoint, not "
                "the reviews. Re-run to resume.",
                flush=True,
            )
            break

    wall = time.perf_counter() - started
    rows, failures = summarise(out)
    spent = cost_usd(stats)
    caveat = "" if stats.cache_reported else " (no cache data: all-miss upper bound)"

    print()
    print(
        f"[batch]  {labelled} labelled, {rejected} {PARSE_ERROR}, "
        f"{call_errors} call error(s) this run"
    )
    print(f"[file]   {rows} rows in {out} ({failures} {PARSE_ERROR})")
    print(
        f"[stats]  {stats.calls} calls, {stats.retries} retries, "
        f"in={stats.prompt_tokens} out={stats.completion_tokens}, "
        f"wall {_clock(wall)}, ${spent:.4f}{caveat}"
    )
    if stats.model:
        print(f"[served] {stats.model}")
    log_note(
        f"run end: {labelled} labelled, {rejected} {PARSE_ERROR}, "
        f"{call_errors} call_error, {stats.calls} calls, ${spent:.4f}, {_clock(wall)}",
        log,
    )

    if not verify:
        return 0
    if rows != len(frame):
        print(f"[verify] skipped: {rows} of {len(frame)} rows - run again to finish")
        return 0
    return verify_output(out, frame)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "--limit",
        type=int,
        default=None,
        help="label only the first N missing reviews (the trial batch)",
    )
    parser.add_argument("--data", default=str(CORPUS), help="unlabelled corpus CSV")
    parser.add_argument("--out", default=str(OUT), help="append-only output CSV")
    parser.add_argument("--log", default=str(REPAIR_LOG), help="repair log")
    parser.add_argument(
        "--retries", type=int, default=1, help="extra attempts after a rejected record"
    )
    parser.add_argument(
        "--no-verify", action="store_true", help="skip the end-of-run check"
    )
    args = parser.parse_args(argv)

    return run(
        limit=args.limit,
        data=pathlib.Path(args.data),
        out=pathlib.Path(args.out),
        log=pathlib.Path(args.log),
        retries=args.retries,
        verify=not args.no_verify,
    )


if __name__ == "__main__":
    sys.exit(main())
