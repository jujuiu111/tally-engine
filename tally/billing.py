"""USD line amounts and approval-gated review state."""
import csv
import json
from datetime import datetime, timezone
from decimal import Decimal, ROUND_HALF_UP
from io import StringIO
from types import MappingProxyType

from tally.ingest import Entry, FIELDS

ZERO = Decimal("0.00")


def amount(entry: Entry | None) -> Decimal:
    if entry is None:
        return ZERO
    return (entry.hours * entry.rate).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def total(entries) -> Decimal:
    return sum(map(amount, entries), ZERO)


def csv_text(value: str) -> str:
    if value.lstrip().startswith(("=", "+", "-", "@")) or value.startswith(("\t", "\r", "\n")):
        return "'" + value
    return value


class Review:
    def __init__(self, entries: dict[int, Entry]):
        self.original = MappingProxyType(dict(entries))
        self._changes: dict[int, Entry | None] = {}
        self._audit: list[dict] = []

    def current(self, row_id: int) -> Entry | None:
        return self._changes.get(row_id, self.original[row_id])

    def approve(self, row_id: int, proposed: Entry | None, *, approved: bool,
                reviewer: str, reason: str) -> None:
        if approved is not True or not reviewer.strip() or not reason.strip():
            raise ValueError("Explicit approval, reviewer name, and reason are required.")
        before = self.current(row_id)
        if proposed is not None:
            proposed = Entry.model_validate(proposed.model_dump())
        if proposed == before:
            raise ValueError("Change at least one field or change the inclusion status.")
        self._audit.append({
            "timestamp_utc": datetime.now(timezone.utc).isoformat(),
            "row": row_id, "reviewer": reviewer.strip(), "reason": reason.strip(),
            "original": self.original[row_id].model_dump(mode="json"),
            "before": before.model_dump(mode="json") if before else None,
            "after": proposed.model_dump(mode="json") if proposed else None,
            "delta_usd": str(amount(proposed) - amount(before)),
        })
        self._changes[row_id] = proposed

    @property
    def revision(self) -> int:
        return len(self._audit)

    def audit_json(self) -> str:
        return json.dumps(self._audit, indent=2)

    def invoice_csv(self) -> str:
        output = StringIO(newline="")
        writer = csv.writer(output)
        writer.writerow(("source_row", *FIELDS, "amount_usd"))
        for row_id in self.original:
            entry = self.current(row_id)
            if entry is not None:
                writer.writerow((row_id, *(csv_text(value) for value in
                                           entry.model_dump(mode="json").values()), amount(entry)))
        return output.getvalue()
