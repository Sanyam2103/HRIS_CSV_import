from __future__ import annotations

import csv
import io

from app.hris.models import RawRow

REQUIRED_HEADERS = (
    "employee_id",
    "employee_name",
    "email",
    "manager_id",
    "manager_email",
    "department",
)


class ParseError(Exception):
    """Raised when the upload cannot be parsed as a valid HRIS CSV."""


def parse_csv(data: bytes) -> list[RawRow]:
    if data is None:
        raise ParseError("The upload was empty or could not be read.")

    try:
        text = data.decode("utf-8-sig")
    except UnicodeDecodeError as exc:
        raise ParseError("The file is not valid UTF-8.") from exc

    if text.strip() == "":
        raise ParseError("The upload was empty.")

    reader = csv.DictReader(io.StringIO(text))
    if reader.fieldnames is None:
        raise ParseError("The file has no header row.")

    headers = [_normalize_header(name) for name in reader.fieldnames]
    if any(h is None or h == "" for h in headers):
        raise ParseError("The file has an empty column header.")
    if len(headers) != len(set(headers)):
        raise ParseError("The file has duplicate column headers.")

    missing = [h for h in REQUIRED_HEADERS if h not in headers]
    if missing:
        raise ParseError(
            "Missing required column(s): " + ", ".join(missing) + "."
        )

    header_map = {normalized: original for original, normalized in zip(reader.fieldnames, headers)}

    rows: list[RawRow] = []
    try:
        for record in reader:
            source_row = reader.line_num
            rows.append(
                RawRow(
                    source_row=source_row,
                    employee_id=_trim(record.get(header_map["employee_id"])),
                    employee_name=_trim(record.get(header_map["employee_name"])),
                    email=_trim(record.get(header_map["email"])).lower(),
                    manager_id=_trim(record.get(header_map["manager_id"])),
                    manager_email=_trim(record.get(header_map["manager_email"])).lower(),
                    department=_trim(record.get(header_map["department"])),
                )
            )
    except csv.Error as exc:
        raise ParseError(f"The file is not valid CSV: {exc}") from exc

    return rows


def _normalize_header(name: str | None) -> str:
    if name is None:
        return ""
    return name.strip().lstrip("\ufeff").lower()


def _trim(value: str | None) -> str:
    if value is None:
        return ""
    return value.strip()
