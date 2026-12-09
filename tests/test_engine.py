import csv
import json
from decimal import Decimal
from io import BytesIO, StringIO

import pytest
from openpyxl import Workbook

from tally.billing import Review, amount, total
from tally.evaluate import evaluate
from tally.explain import explain
from tally.detect import Flag
from tally.ingest import Entry, FIELDS, read_table, validate_table


def entry(**changes):
    values = dict(employee="001", date="2026-11-02", project="Atlas",
                  hours="0.5", rate="2.01", description="Write invoice test cases")
    return Entry.model_validate(values | changes)


def test_csv_mapping_and_validation():
    frame = read_table("time.csv", b"Who,When,Job,H,R,Task\n001,2026-11-02,A,1.5,20,Run test suite\n002,no,A,-2,20,")
    entries, errors = validate_table(frame, dict(zip(FIELDS, frame.columns)))
    assert entries[2].employee == "001"
    assert entries[2].hours == Decimal("1.5")
    assert {(item["row"], item["field"]) for item in errors} == {(3, "date"), (3, "hours")}
    with pytest.raises(ValueError, match="different"):
        validate_table(frame, dict.fromkeys(FIELDS, "Who"))


@pytest.mark.parametrize("content", [b"a,a\n1,2", b"a,b\n1,2,3", b"a,b\n1"])
def test_malformed_csv(content):
    with pytest.raises(ValueError):
        read_table("bad.csv", content)


def test_excel_native_date():
    from datetime import datetime

    book = Workbook()
    book.active.append(list(FIELDS))
    book.active.append(["001", datetime(2026, 11, 2), "Atlas", 1.5, 20, "Run test suite"])
    buffer = BytesIO()
    book.save(buffer)
    entries, errors = validate_table(read_table("time.xlsx", buffer.getvalue()), dict(zip(FIELDS, FIELDS)))
    assert not errors
    assert amount(entries[2]) == Decimal("30.00")


def test_rounding_and_review():
    original = entry(description="=example")
    assert amount(original) == Decimal("1.01")
    assert total([original, original]) == Decimal("2.02")
    review = Review({2: original, 3: entry()})
    with pytest.raises(ValueError):
        review.approve(2, None, approved=False, reviewer="Demo", reason="Duplicate")
    assert review.current(2) == original
    review.approve(2, None, approved=True, reviewer="Demo", reason="Duplicate")
    review.approve(3, entry(hours="2", description="=example"), approved=True, reviewer="Demo", reason="Verified")
    audit = json.loads(review.audit_json())
    assert audit[0]["original"]["hours"] == "0.5"
    assert audit[0]["delta_usd"] == "-1.01"
    invoice, = csv.DictReader(StringIO(review.invoice_csv()))
    assert invoice["amount_usd"] == "4.02"
    assert invoice["description"] == "'=example"


def test_detector_evaluation():
    report = evaluate()
    assert report["true_positives"] == 7
    assert report["false_positives"] == [(10, "vague_description")]
    assert report["false_negatives"] == [(11, "unusual_rate")]
    assert report["gross_discrepancy_on_correctly_flagged_rows_usd"] == "4480.00"


def test_rules_without_key(monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    assert explain(Flag(2, "duplicate", "Matches row 1.", "Check records."), True) == (
        "Matches row 1. Check records.", "Rules")
