from __future__ import annotations

from collections import Counter

from app.hris.models import Employee, RawRow, RowError


def classify_identity(rows: list[RawRow]) -> tuple[list[Employee], list[RowError]]:
    id_counts: Counter[str] = Counter()
    email_counts: Counter[str] = Counter()
    for row in rows:
        if row.employee_id:
            id_counts[row.employee_id] += 1
        if row.email:
            email_counts[row.email] += 1

    duplicate_ids = {key for key, count in id_counts.items() if count > 1}
    duplicate_emails = {key for key, count in email_counts.items() if count > 1}

    accepted: list[Employee] = []
    errors: list[RowError] = []

    for row in rows:
        problems: list[str] = []
        if not row.employee_id:
            problems.append("employee_id is required")
        if not row.email:
            problems.append("email is required")
        if row.employee_id and row.employee_id in duplicate_ids:
            problems.append(f"duplicate employee_id '{row.employee_id}'")
        if row.email and row.email in duplicate_emails:
            problems.append(f"duplicate email '{row.email}'")

        if problems:
            errors.append(RowError(source_row=row.source_row, message="; ".join(problems)))
            continue

        accepted.append(
            Employee(
                source_row=row.source_row,
                employee_id=row.employee_id,
                employee_name=row.employee_name,
                email=row.email,
                manager_id=row.manager_id,
                manager_email=row.manager_email,
                department=row.department,
            )
        )

    return accepted, errors
