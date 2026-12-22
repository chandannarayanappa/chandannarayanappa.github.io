"""Make a local review queue without copying ticket bodies into the output."""
import csv
import sys
from triage import Router


def process(stream, output, model):
    rows = csv.DictReader(stream)
    if not {"id", "text"} <= set(rows.fieldnames or []):
        raise ValueError("Expected id and text columns")
    seen, queue = set(), []
    for row in rows:
        key = (row["id"] or "").strip()
        if not key or key in seen:
            raise ValueError(f"Missing or duplicate ID at line {rows.line_num}")
        seen.add(key)
        try:
            result = model.predict(row["text"])
            team, reason, margin = result["team"], result["reason"], result["margin"]
        except ValueError:
            team, reason, margin = "review", "missing or oversized text", ""
        safe = "'" + key if key.startswith(("=", "+", "-", "@")) else key
        queue.append((safe, team, reason, margin))
    if not queue:
        raise ValueError("Empty ticket export")
    writer = csv.writer(output)
    writer.writerow(["id", "suggestion", "reason", "score_gap"])
    writer.writerows(sorted(queue, key=lambda row: row[1] != "review"))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Usage: python batch.py tickets.csv > queue.csv")
    try:
        with open(sys.argv[1], encoding="utf-8-sig", newline="") as stream:
            process(stream, sys.stdout, Router())
    except (OSError, ValueError, csv.Error) as exc:
        sys.exit(str(exc))
