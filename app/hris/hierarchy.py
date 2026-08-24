from __future__ import annotations

from collections import Counter

from app.hris.models import Employee, ManagerCount, RowError


def analyze_hierarchy(
    accepted: list[Employee],
) -> tuple[list[RowError], list[Employee], list[ManagerCount], list[Employee]]:
    by_id = {emp.employee_id: emp for emp in accepted}
    by_email = {emp.email: emp for emp in accepted}

    errors: list[RowError] = []
    roots: list[Employee] = []
    edges: dict[str, str] = {}

    for emp in accepted:
        manager, error, is_root = _resolve_manager(emp, by_id, by_email)
        if error:
            errors.append(RowError(source_row=emp.source_row, message=error))
            continue
        if is_root:
            roots.append(emp)
            continue
        assert manager is not None
        edges[emp.employee_id] = manager.employee_id

    report_counts = Counter(edges.values())
    managers = [
        ManagerCount(employee=by_id[manager_id], direct_reports=count)
        for manager_id, count in report_counts.items()
        if manager_id in by_id
    ]
    managers.sort(key=lambda item: (item.employee.source_row, item.employee.employee_id))

    cyclic_ids = _cycle_members(edges)
    cyclic = [emp for emp in accepted if emp.employee_id in cyclic_ids]
    cyclic.sort(key=lambda emp: emp.source_row)

    return errors, roots, managers, cyclic


def _resolve_manager(
    emp: Employee,
    by_id: dict[str, Employee],
    by_email: dict[str, Employee],
) -> tuple[Employee | None, str | None, bool]:
    has_id = bool(emp.manager_id)
    has_email = bool(emp.manager_email)

    # An employee who does not report to anyone is a root.
    if not has_id and not has_email:
        return None, None, True

    id_match = by_id.get(emp.manager_id) if has_id else None
    email_match = by_email.get(emp.manager_email) if has_email else None

    if has_id and has_email:
        if id_match is None and email_match is None:
            return None, (
                f"manager not found for manager_id '{emp.manager_id}' "
                f"and manager_email '{emp.manager_email}'"
            ), False
        if id_match is None:
            return None, f"manager not found for manager_id '{emp.manager_id}'", False
        if email_match is None:
            return None, f"manager not found for manager_email '{emp.manager_email}'", False

                
        if id_match.employee_id != email_match.employee_id:
            return None, (
                f"manager_id '{emp.manager_id}' and manager_email '{emp.manager_email}' "
                "refer to different employees"
            ), False
        manager = id_match
    elif has_id:
        if id_match is None:
            return None, f"manager not found for manager_id '{emp.manager_id}'", False
        manager = id_match
    else:
        if email_match is None:
            return None, f"manager not found for manager_email '{emp.manager_email}'", False
        manager = email_match

    if manager.employee_id == emp.employee_id:
        return None, "employee cannot manage themselves", False

    return manager, None, False


def _cycle_members(edges: dict[str, str]) -> set[str]:
    """Employees that belong to a reporting cycle (SCC size > 1).

    An employee who only reports *into* a cycle is not included.
    """
    if not edges:
        return set()

    nodes = set(edges) | set(edges.values())
    index = 0
    stack: list[str] = []
    on_stack: set[str] = set()
    indices: dict[str, int] = {}
    lowlink: dict[str, int] = {}
    cyclic: set[str] = set()

    def strongconnect(node: str) -> None:
        nonlocal index
        indices[node] = index
        lowlink[node] = index
        index += 1
        stack.append(node)
        on_stack.add(node)

        successor = edges.get(node)
        if successor is not None:
            if successor not in indices:
                strongconnect(successor)
                lowlink[node] = min(lowlink[node], lowlink[successor])
            elif successor in on_stack:
                lowlink[node] = min(lowlink[node], indices[successor])

        if lowlink[node] == indices[node]:
            component: list[str] = []
            while True:
                member = stack.pop()
                on_stack.remove(member)
                component.append(member)
                if member == node:
                    break
            if len(component) > 1:
                cyclic.update(component)

    for node in nodes:
        if node not in indices:
            strongconnect(node)

    return cyclic
