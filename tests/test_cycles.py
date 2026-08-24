from app.hris.analyze import analyze
from app.hris.parsing import ParseError
import pytest


def _csv(body: str) -> bytes:
    header = "employee_id,employee_name,email,manager_id,manager_email,department\n"
    return (header + body).encode("utf-8")


def test_cycle_members_do_not_include_employee_who_reports_into_the_cycle():
    data = _csv(
        "A,Alice,alice@example.com,B,,\n"
        "B,Bob,bob@example.com,A,,\n"
        "C,Carol,carol@example.com,A,,\n"
        "D,Dana,dana@example.com,,,\n"
    )

    result = analyze(data)

    cyclic_ids = {emp.employee_id for emp in result.cyclic}
    assert cyclic_ids == {"A", "B"}
    assert "C" not in cyclic_ids
    assert {emp.employee_id for emp in result.roots} == {"D"}

    counts = {item.employee.employee_id: item.direct_reports for item in result.managers}
    assert counts["A"] == 2  # B (cycle) and C (into cycle)
    assert counts["B"] == 1  # A


def test_malformed_upload_missing_headers_raises_parse_error():
    data = b"name,email\nAda,ada@example.com\n"
    with pytest.raises(ParseError, match="Missing required column"):
        analyze(data)


def test_utf8_bom_and_quoted_comma_in_name():
    raw = (
        "\ufeffemployee_id,employee_name,email,manager_id,manager_email,department\n"
        'E1,"Hopper, Grace",grace@example.com,,,\n'
    )
    result = analyze(raw.encode("utf-8"))
    assert result.total_source_rows == 1
    assert result.accepted[0].employee_name == "Hopper, Grace"
    assert result.accepted[0].email == "grace@example.com"
