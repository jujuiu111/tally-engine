"""Score labeled row-and-rule pairs and reconcile known dollar discrepancies."""
import json
from decimal import Decimal
from pathlib import Path

import pandas as pd

from tally.billing import amount, total
from tally.detect import detect
from tally.ingest import Entry, FIELDS, read_table, validate_table

DATA = Path(__file__).resolve().parents[1] / "data"


def evaluate(directory: Path = DATA) -> dict:
    def read(filename):
        path = directory / filename
        frame = read_table(path.name, path.read_bytes())
        entries, errors = validate_table(frame, {field: field for field in FIELDS})
        if errors:
            raise ValueError(errors)
        return entries

    entries = read("timesheet.csv")
    history = read("history.csv")
    labels = pd.read_csv(directory / "labels.csv", dtype=str, keep_default_na=False)
    if sorted(map(int, labels.row)) != sorted(entries):
        raise ValueError("Labels must cover each source row exactly once.")
    truth, changes = set(), {}
    for label in labels.itertuples(index=False):
        row = int(label.row)
        truth.update((row, kind) for kind in label.kinds.split("|") if kind)
        values = entries[row].model_dump()
        for field in ("hours", "rate"):
            value = getattr(label, f"corrected_{field}")
            if value:
                values[field] = value
        expected = None if label.exclude == "yes" else Entry.model_validate(values)
        changes[row] = amount(entries[row]) - amount(expected)

    predicted = {(flag.row, flag.kind) for flag in detect(entries, history)}
    hits = predicted & truth
    matched_rows = {row for row, _ in hits}
    gross = sum(map(abs, changes.values()), Decimal("0.00"))
    surfaced = sum((abs(changes[row]) for row in matched_rows), Decimal("0.00"))
    return {
        "true_positives": len(hits),
        "false_positives": sorted(predicted - truth),
        "false_negatives": sorted(truth - predicted),
        "precision": len(hits) / len(predicted) if predicted else 0.0,
        "recall": len(hits) / len(truth) if truth else 0.0,
        "original_invoice_usd": str(total(entries.values())),
        "ground_truth_invoice_usd": str(total(entries.values()) - sum(changes.values())),
        "gross_discrepancy_usd": str(gross),
        "gross_discrepancy_on_correctly_flagged_rows_usd": str(surfaced),
    }


if __name__ == "__main__":
    print(json.dumps(evaluate(), indent=2))
