from app.hris.analyze import analyze


def _csv(body: str) -> bytes:
    header = "employee_id,employee_name,email,manager_id,manager_email,department\n"
    return (header + body).encode("utf-8")


def test_duplicate_id_and_email_rows_are_all_invalid_and_cannot_be_managers():
    data = _csv(
        "E1,Dup One,dup1@example.com,,,\n"
        "E1,Dup Two,dup2@example.com,,,\n"
        "E2,Reports To Dup,unique@example.com,E1,\n"
        "E3,Email Twin A,shared@example.com,,,\n"
        "E4,Email Twin B,shared@example.com,,,\n"
        "E5,Reports By Email,e5@example.com,,shared@example.com\n"
        "E6,Valid Root,root@example.com,,,\n"
    )

    result = analyze(data)

    accepted_ids = {emp.employee_id for emp in result.accepted}
    assert accepted_ids == {"E2", "E5", "E6"}
    assert result.total_source_rows == 7

    error_rows = {err.source_row for err in result.errors}
    # header is row 1; first data row is 2
    assert 2 in error_rows and 3 in error_rows  # duplicate E1
    assert 5 in error_rows and 6 in error_rows  # duplicate email
    assert any("manager not found for manager_id 'E1'" in err.message for err in result.errors)
    assert any("manager not found for manager_email 'shared@example.com'" in err.message for err in result.errors)

    assert {emp.employee_id for emp in result.roots} == {"E6"}
    assert result.managers == []


def test_identity_invalid_rows_are_excluded_from_accepted_count():
    data = _csv(
        ",Missing Id,a@example.com,,,\n"
        "E1,Missing Email,,,,\n"
        "E2,Ok,ok@example.com,,,\n"
    )
    result = analyze(data)
    assert result.total_source_rows == 3
    assert [emp.employee_id for emp in result.accepted] == ["E2"]
    assert len(result.errors) == 2
