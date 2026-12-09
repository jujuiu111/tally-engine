"""Parse tabular input and validate mapped records."""
import csv
from datetime import date, datetime
from decimal import Decimal
from io import BytesIO, StringIO
from pathlib import Path

import pandas as pd
from pydantic import BaseModel, ConfigDict, Field, ValidationError, field_validator


class Entry(BaseModel):
    model_config = ConfigDict(frozen=True, str_strip_whitespace=True)

    employee: str = Field(min_length=1, max_length=100)
    date: date
    project: str = Field(min_length=1, max_length=100)
    hours: Decimal = Field(gt=0, le=10000, decimal_places=4, allow_inf_nan=False)
    rate: Decimal = Field(ge=0, le=100000, decimal_places=2, allow_inf_nan=False)
    description: str = Field(max_length=2000)

    @field_validator("date", mode="before")
    @classmethod
    def parse_date(cls, value):
        if isinstance(value, datetime):
            return value.date()
        if isinstance(value, str):
            return date.fromisoformat(value.strip())
        if isinstance(value, date):
            return value
        raise ValueError("Use an ISO date (YYYY-MM-DD) or a native Excel date cell")


FIELDS = tuple(Entry.model_fields)


def read_table(name: str, content: bytes) -> pd.DataFrame:
    suffix = Path(name).suffix.lower()
    if suffix == ".csv":
        records = csv.reader(StringIO(content.decode("utf-8-sig"), newline=""), strict=True)
        headers = next(records, [])
        if not headers or len(headers) != len(set(headers)) or any(not name.strip() for name in headers):
            raise ValueError("CSV headers must be unique and non-empty.")
        rows = []
        for number, record in enumerate(records, 2):
            if len(record) != len(headers):
                raise ValueError(f"CSV record {number} has {len(record)} fields, expected {len(headers)}.")
            rows.append(record)
        frame = pd.DataFrame(rows, columns=headers)
    elif suffix in {".xlsx", ".xls"}:
        engine = "openpyxl" if suffix == ".xlsx" else "xlrd"
        frame = pd.read_excel(BytesIO(content), engine=engine, dtype=object, keep_default_na=False)
    else:
        raise ValueError("Upload a CSV, XLSX, or XLS file.")
    if frame.empty:
        raise ValueError("The file contains no data rows.")
    return frame


def validate_table(frame: pd.DataFrame, mapping: dict[str, str]) -> tuple[dict[int, Entry], list[dict]]:
    if (set(mapping) != set(FIELDS) or len(set(mapping.values())) != len(FIELDS)
            or not set(mapping.values()).issubset(frame.columns)):
        raise ValueError("Map each required field to a different source column.")
    entries, errors = {}, []
    for row_id, raw in enumerate(frame.to_dict("records"), 2):
        values = {field: raw[column] for field, column in mapping.items()}
        for field in ("employee", "project", "description"):
            values[field] = str(values[field])
        try:
            entries[row_id] = Entry.model_validate(values)
        except ValidationError as exc:
            errors.extend({"row": row_id, "field": ".".join(map(str, issue["loc"])),
                           "message": issue["msg"]} for issue in exc.errors())
    return entries, errors
