"""Explainable row-level flags. Suggestions never update review state."""
from collections import defaultdict
from dataclasses import dataclass
from decimal import Decimal
from statistics import median

from tally.billing import amount
from tally.ingest import Entry

D = Decimal


@dataclass(frozen=True)
class Flag:
    row: int
    kind: str
    detail: str
    recommendation: str
    impact: Decimal | None = None
    field: str | None = None
    suggested: Decimal | None = None


def detect(entries: dict[int, Entry], history: dict[int, Entry]) -> list[Flag]:
    by_employee = defaultdict(list)
    daily = defaultdict(lambda: D(0))
    for prior in history.values():
        by_employee[prior.employee].append(prior)
    for entry in entries.values():
        daily[entry.employee, entry.date] += entry.hours

    seen = {}
    flags = []
    for row, entry in entries.items():
        key = (entry.employee, entry.date, entry.project, entry.hours,
               entry.rate, " ".join(entry.description.casefold().split()))
        if key in seen:
            flags.append(Flag(row, "duplicate", f"Matches source row {seen[key]}.",
                              "Check whether both entries represent separate work.", -amount(entry)))
        else:
            seen[key] = row

        hours = daily[entry.employee, entry.date]
        if hours > 12:
            flags.append(Flag(row, "daily_hours", f"Employee logged {hours} hours that day.",
                              "Reconcile all lines for that employee and day."))

        if key[-1] in {"work", "admin", "misc", "meeting", "support", "tasks"} or len(key[-1].split()) < 3:
            flags.append(Flag(row, "vague_description", "Task lacks a specific activity or outcome.",
                              "Ask for an action and deliverable before invoicing."))

        prior = [item for item in by_employee[entry.employee]
                 if item.project == entry.project and item.date < entry.date]
        if len(prior) < 3:
            continue
        for field in ("hours", "rate"):
            values = [getattr(item, field) for item in prior]
            center = median(values)
            deviation = median(abs(value - center) for value in values)
            current = getattr(entry, field)
            candidates = (current / 10, current * 10, current / 100, current * 100)
            if center > 0 and abs(current - center) >= center * D(".85"):
                for candidate in candidates:
                    if candidate > 0 and abs(candidate - center) <= center * D(".15"):
                        try:
                            corrected = Entry.model_validate({**entry.model_dump(), field: candidate})
                        except ValueError:
                            continue
                        flags.append(Flag(row, "decimal_error", f"{field} differs from historical median {center}.",
                                          f"Verify whether {candidate} was intended.",
                                          amount(corrected) - amount(entry), field, candidate))
                        break
            if field == "rate" and abs(current - center) > max(4 * deviation, center * D(".25"), D(10)):
                corrected = entry.model_copy(update={"rate": center})
                flags.append(Flag(row, "unusual_rate", f"Rate {current} versus historical median {center} (MAD {deviation}).",
                                  "Confirm the contracted rate before making any adjustment.",
                                  amount(corrected) - amount(entry), field, center))
    return flags
