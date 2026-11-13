"""What a question asks for: company, metric, consolidated or standalone, fiscal year."""

import re
from dataclasses import dataclass


@dataclass(frozen=True)
class Metric:
    name: str
    kind: str  # "line" (a row in a financial statement), "dividend", "auditor" or "role"
    trigger: str  # regex on the question
    label: str = ""  # regex for the row label, for kind "line"
    expand: str = ""  # words added to the retrieval query
    role: str = ""  # regex for the role title, for kind "role"
    fallback_role: str = ""  # tried when no one holds `role`
    unit: str = ""  # fixed unit, where the page's unit does not apply
    max_value: float = float("inf")


# Order matters: the first trigger that matches wins.
METRICS = [
    Metric("eps", "line", r"\beps\b|earnings per (equity )?share",
           r"basic(?: earnings per (?:equity )?share)?", "earnings per equity share basic diluted",
           max_value=1e5, unit="INR"),
    Metric("dividend", "dividend", r"dividend", expand="dividend per equity share final interim board recommended"),
    Metric("other_income", "line", r"other income", r"other income(?:, net)?", "other income statement profit loss"),
    Metric("employee_cost", "line", r"employee (benefits? )?(expense|cost)s?|staff cost|personnel cost",
           r"employee benefits? expenses?", "employee benefits expense statement profit loss"),
    Metric("profit", "line", r"net profit|profit after tax|profit for the (year|period)|net income|\bpat\b",
           r"(?:net )?profit for the (?:year|period)", "profit for the year statement profit loss"),
    Metric("revenue", "line", r"revenue|\bsales\b|turnover", r"revenue from operations",
           "revenue from operations statement profit loss income"),
    Metric("total_assets", "line", r"total (\w+ )?assets", r"total assets", "total assets balance sheet"),
    Metric("cash", "line", r"cash and cash equivalents|cash balance", r"cash and cash equivalents",
           "cash and cash equivalents balance sheet"),
    Metric("total_equity", "line", r"total (\w+ )?equity|net worth|shareholders'? funds",
           r"total equity(?! and)", "total equity balance sheet equity share capital other equity"),
    Metric("auditor", "auditor", r"auditor|\baudits?\b|audited by", expand="statutory auditors chartered accountants firm registration LLP"),
    # Many Indian companies have no CEO title; the Managing Director is the top executive.
    Metric("ceo", "role", r"\bceo\b|chief executive", role=r"chief executive officer",
           expand="chief executive officer managing director key managerial personnel",
           fallback_role=r"(?<!joint )(?<!deputy )managing director"),
    Metric("cfo", "role", r"\bcfo\b|chief financial", role=r"chief financial officer",
           expand="chief financial officer key managerial personnel"),
    Metric("company_secretary", "role", r"company secretary", role=r"company secretary",
           expand="company secretary compliance officer key managerial personnel"),
]


@dataclass
class Question:
    text: str
    report_id: str | None
    metric: Metric | None
    scope: str  # "consolidated" or "standalone"
    year: int | None  # fiscal year, by the calendar year it ends in
    previous_year: bool = False


def find_metric(text: str) -> Metric | None:
    for m in METRICS:
        if re.search(m.trigger, text, re.I):
            return m
    return None


def find_year(text: str) -> int | None:
    t = text.lower()
    patterns = [  # ranges first: "FY2025-26" is fiscal 2026, not 2025
        (r"(?<!\d)(20\d\d)\s*-\s*(\d\d)\b", lambda m: 2000 + int(m[2])),
        (r"\bfy\s?'?(\d{4})\b", lambda m: int(m[1])),
        (r"\bfy\s?'?(\d{2})\b", lambda m: 2000 + int(m[1])),
        (r"fiscal (?:year )?(20\d\d)\b", lambda m: int(m[1])),
        (r"(?:march 31,?\s*|31(?:st)? march,?\s*)(20\d\d)", lambda m: int(m[1])),
    ]
    for p, f in patterns:
        m = re.search(p, t)
        if m:
            return f(m)
    return None


def parse(text: str, reports) -> Question:
    """reports: objects with .id and .aliases."""
    low = text.lower()
    report_id = None
    for r in reports:
        if any(re.search(r"\b" + re.escape(a) + r"\b", low) for a in r.aliases):
            report_id = r.id
            break
    scope = "standalone" if "standalone" in low else "consolidated"
    return Question(text, report_id, find_metric(text), scope, find_year(text),
                    previous_year=bool(re.search(r"previous (fiscal )?year|prior year|last year", low)))
