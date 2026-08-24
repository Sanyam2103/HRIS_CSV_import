from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class RawRow:
    source_row: int
    employee_id: str
    employee_name: str
    email: str
    manager_id: str
    manager_email: str
    department: str


@dataclass(frozen=True)
class Employee:
    source_row: int
    employee_id: str
    employee_name: str
    email: str
    manager_id: str
    manager_email: str
    department: str


@dataclass(frozen=True)
class RowError:
    source_row: int
    message: str


@dataclass(frozen=True)
class ManagerCount:
    employee: Employee
    direct_reports: int


@dataclass
class PreviewResult:
    total_source_rows: int
    accepted: list[Employee] = field(default_factory=list)
    errors: list[RowError] = field(default_factory=list)
    roots: list[Employee] = field(default_factory=list)
    managers: list[ManagerCount] = field(default_factory=list)
    cyclic: list[Employee] = field(default_factory=list)
