from __future__ import annotations

from app.hris.hierarchy import analyze_hierarchy
from app.hris.identity import classify_identity
from app.hris.models import PreviewResult
from app.hris.parsing import parse_csv


def analyze(data: bytes) -> PreviewResult:
    rows = parse_csv(data)
    accepted, identity_errors = classify_identity(rows)
    manager_errors, roots, managers, cyclic = analyze_hierarchy(accepted)
    errors = identity_errors + manager_errors
    errors.sort(key=lambda err: err.source_row)
    return PreviewResult(
        total_source_rows=len(rows),
        accepted=accepted,
        errors=errors,
        roots=roots,
        managers=managers,
        cyclic=cyclic,
    )
