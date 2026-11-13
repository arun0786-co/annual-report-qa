"""Pull candidate answers out of a page's text.

Statement rows come out of the PDF as one line each: a label, sometimes a note number,
then one value per column. The column order is read from the dates above the row.
"""

import re
from dataclasses import dataclass

NUMBER = re.compile(r"\(?-?\d[\d,]*(?:\.\d+)?\)?")
DATE_YEAR = re.compile(
    r"(?:march\s+31,?\s*|31(?:st)?\s+march,?\s*|31\.03\.)(20\d\d)|\b(20\d\d)\s*-\s*(\d\d)\b|\bfy\s?'?(\d\d)\b", re.I)
UNIT = re.compile(r"\b(million|crore|lakh|billion)s?\b", re.I)
# Text left over on a column-header line once the dates are removed
HEADER_WORDS = re.compile(r"\b(as at|year ended|for the year ended|notes?|in|₹|inr|million|restated|audited)\b", re.I)


@dataclass
class Candidate:
    value: float | str
    page: int
    line: str
    score: float = 0.0
    unit: str | None = None


def parse_number(tok: str) -> float | None:
    neg = tok.startswith("(") and tok.endswith(")")
    t = tok.strip("()").replace(",", "")
    try:
        v = float(t)
    except ValueError:
        return None
    return -v if neg else v


def numbers(text: str) -> list[tuple[str, float]]:
    out = []
    for m in NUMBER.finditer(text):
        tok = m.group(0)
        if tok.count("(") != tok.count(")"):
            tok = tok.strip("()")
        v = parse_number(tok)
        if v is not None:
            out.append((tok, v))
    return out


def line_years(line: str) -> list[int]:
    years = []
    for m in DATE_YEAR.finditer(line):
        if m[1]:
            years.append(int(m[1]))
        elif m[2]:
            years.append(2000 + int(m[3]))
        else:
            years.append(2000 + int(m[4]))
    return years


def is_header_line(line: str) -> bool:
    if not line_years(line):
        return False
    rest = DATE_YEAR.sub(" ", line)
    rest = HEADER_WORDS.sub(" ", rest)
    return len(re.findall(r"[A-Za-z]{2,}", rest)) <= 3


def is_filler(line: str) -> bool:
    """Header text with no dates, such as "Year ended" or "In ₹ Million"."""
    return not re.search(r"[A-Za-z]{2,}", HEADER_WORDS.sub(" ", line))


def column_years(lines: list[str], idx: int) -> list[int]:
    """Years of the value columns for row idx: the last block of date lines above it."""
    block: list[int] = []
    in_block = False
    for line in lines[:idx]:
        if is_header_line(line):
            if not in_block:
                block = []
                in_block = True
            block += line_years(line)
        elif in_block and is_filler(line):
            continue
        elif line.strip():
            in_block = False
    return block


def only_values(rest: str) -> bool:
    """True if what follows a row label is just values: no further words."""
    rest = re.sub(r"\([^)]*\)", " ", rest)  # (A), (Refer to Note 15), (In ₹)
    return not re.search(r"[A-Za-z]{2,}", rest)


def page_unit(text: str) -> str | None:
    m = UNIT.search(text)
    return m[1].lower() if m else None


def page_scope(text: str) -> str | None:
    c = len(re.findall(r"consolidated", text, re.I))
    s = len(re.findall(r"standalone", text, re.I))
    if c == s:
        return None
    return "consolidated" if c > s else "standalone"


def pick_column(values: list[float], years: list[int], target: int | None, fiscal_year: int,
                note_like: bool) -> float | None:
    if not values:
        return None
    if years and len(values) > len(years) and note_like:
        values = values[len(values) - len(years):]
    elif not years and len(values) >= 3 and note_like:
        values = values[1:]
    target = target or fiscal_year
    if years and target in years and len(values) >= len(years):
        return values[years.index(target)]
    if target == fiscal_year:
        return values[0]
    if target == fiscal_year - 1 and len(values) >= 2:
        return values[1]
    return None


def statement_rows(page_number: int, text: str, label: str, target_year: int | None, fiscal_year: int,
                   max_value: float = float("inf")) -> list[Candidate]:
    lines = text.splitlines()
    rx = re.compile(r"^\s*(?:[-•]\s*)?(" + label + r")\b(.*)$", re.I)
    unit = page_unit(text)
    out = []
    for i, line in enumerate(lines):
        m = rx.match(line)
        if not m or not only_values(m[2]):
            continue
        nums = numbers(m[2])
        if not nums:
            continue
        first_tok = nums[0][0]
        note_like = "," not in first_tok and abs(nums[0][1]) < 100
        value = pick_column([v for _, v in nums], column_years(lines, i), target_year, fiscal_year, note_like)
        if value is None or abs(value) > max_value:
            continue
        out.append(Candidate(value, page_number, line.strip(), unit=unit))
    return out


def flat(text: str) -> str:
    return re.sub(r"\s+", " ", text)


# The stretch between "dividend" and the amount may not contain another "dividend", so one
# match never spans two dividends in the same sentence.
_GAP = r"((?:(?!dividend)[^.]){0,80}?)"
_AMOUNT = r"\s*(?:₹|`|rs\.?|inr|[hik])?\s*(\d+(?:\.\d+)?)"
DIVIDEND = re.compile(r"dividends?\b" + _GAP + r"(?:of|to|were|was|is)" + _AMOUNT
                      + r"\s*(?:\([^)]*\)\s*)?(?:/-\s*)?per\s+(?:equity\s+)?share", re.I)
# "dividends paid per equity share were ₹ 11"; not "per equity share of ₹ 10", a face value
DIVIDEND_AFTER = re.compile(r"dividends?\b" + _GAP + r"per\s+(?:equity\s+)?share\s+(?:were|was|is)" + _AMOUNT, re.I)
KIND = re.compile(r"\b(final|interim|total|aggregate|cash)\b", re.I)
EARLIER = re.compile(r"previous (?:financial )?year|a year earlier|last year", re.I)


def sentence(t: str, start: int, end: int) -> tuple[str, str, str]:
    """The sentence around a match: whole, up to just after the match, and after it."""
    a = t.rfind(". ", 0, start)
    a = a + 2 if a >= 0 else 0
    b = t.find(". ", end)
    b = b if b >= 0 else len(t)
    return t[a:b], t[a: end + 15], t[end:b]


def dividends(page_number: int, text: str, wanted: str | None, year: int | None = None) -> list[Candidate]:
    """Dividend per share statements. The kind (final, interim, total) is the word just
    before "dividend". A sentence that names a different fiscal year, or the previous
    year, is marked down: reports usually also describe last year's dividend."""
    out = []
    t = flat(text)
    for rx in (DIVIDEND, DIVIDEND_AFTER):
        for m in rx.finditer(t):
            kinds = KIND.findall(t[max(0, m.start() - 40): m.start()])
            kind = kinds[-1].lower() if kinds else ""
            if kind == "aggregate" or (kind == "cash" and "paid" in m[0].lower()):
                kind = "total"
            v = float(m[2])
            if v <= 0 or v > 10000:
                continue
            score = 1.0 if wanted and kind == wanted else (0.3 if not wanted or not kind else 0.0)
            s, upto, after = sentence(t, m.start(), m.end())
            # "... of ₹ 57 per share for the year ended 31 March 2025": the year after the
            # amount says which year it is for; otherwise look before it
            years = line_years(after) or line_years(upto)
            if (year and years and year not in years) or EARLIER.search(upto):
                score -= 1.0
            out.append(Candidate(v, page_number, s[:200], score=score, unit="INR"))
    return out


FIRM = re.compile(r"(?:M/s\.?\s*)?((?:[A-Z&][A-Za-z&.']*\s+){1,6}LLP)\b")


def auditors(page_number: int, text: str) -> list[Candidate]:
    t = flat(text)
    out = []
    for m in re.finditer(r"statutory auditors?", t, re.I):
        window = t[max(0, m.start() - 250): m.end() + 250]
        for f in FIRM.finditer(window):
            name = re.sub(r"\s+", " ", f[1]).strip()
            out.append(Candidate(name, page_number, window[:160]))
    return out


NAME_TOKEN = r"(?:[A-Z]\.\s?)*[A-Z][a-z]+"
NOT_NAMES = frozenset("""
The Our Its This Chief Executive Officer Financial Company Secretary Director Managing Senior Vice
President Group Limited Board Members Member Committee Chairman Chairperson Independent Mr Ms
Mrs Dr Shri Smt Sri Kum And Of As Whole Time Global Head Deputy Joint Compliance Key Managerial
Personnel Appointed Name Designation Place Date
""".split())


def _clean_name(raw: str) -> str | None:
    parts = re.sub(r"\(\d+\)", " ", raw).split()
    while parts and parts[0].rstrip(".") in NOT_NAMES:
        parts = parts[1:]
    while parts and parts[-1].rstrip(".") in NOT_NAMES:
        parts = parts[:-1]
    if any(p.rstrip(".") in NOT_NAMES for p in parts):
        return None
    full = [p for p in parts if len(p.rstrip(".")) > 1]
    if not 2 <= len(full) <= 4:
        return None
    return " ".join(parts)


def people(page_number: int, text: str, role: str) -> list[Candidate]:
    t = flat(text)
    out = []
    name = rf"({NAME_TOKEN}(?:\s+{NAME_TOKEN}){{1,3}})"
    bridge = r"(?:\(\d+\))?\s*(?:\(DIN[^)]{0,20}\))?\s*,?\s*(?:as\s+(?:the\s+)?)?(?:(?:Executive Director|Senior Vice President|Whole[- ]time Director|President)\s+(?:and|&)\s+)?"
    # names are matched case-sensitively, the role title is not
    rx = re.compile(r"(?:(?:Mr|Ms|Mrs|Dr|Shri|Smt|Sri)\.?\s+)?" + name + bridge + "(?i:" + role + ")")
    for m in rx.finditer(t):
        n = _clean_name(m[1])
        if n:
            out.append(Candidate(n, page_number, m[0][:160]))
    return out
