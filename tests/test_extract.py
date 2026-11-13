from arqa import extract

PL = """CONSOLIDATED STATEMENT OF PROFIT AND LOSS
(₹ in million)
Notes Year ended
March 31, 2026
Year ended
March 31, 2025
Revenue from operations 22 926,240 890,884
Other income 23.1 38,737.50 38,840.25
Profit for the year 132,655 132,180
Earnings per equity share
Basic 12.60 12.56
Basic 10,476,247,846 10,456,741,552
Cash and cash equivalents at the end of the year 15 105,555 121,974
Exceptional items (1,234) 567
"""


def rows(label, year=None, fy=2026, **kw):
    return [c.value for c in extract.statement_rows(1, PL, label, year, fy, **kw)]


def test_note_numbers_are_skipped_and_columns_follow_the_header():
    assert rows("revenue from operations") == [926240]
    assert rows("revenue from operations", year=2025) == [890884]
    assert rows("other income") == [38737.5]  # decimal note number 23.1


def test_row_without_note_number():
    assert rows("profit for the year") == [132655]


def test_label_must_be_followed_by_values_only():
    # the cash flow line has more words after the label, so it is not the balance
    assert rows("cash and cash equivalents") == []


def test_value_limit_drops_share_counts():
    assert rows("basic", max_value=1e5) == [12.60]


def test_parenthesised_numbers_are_negative():
    assert rows("exceptional items") == [-1234]


def test_column_order_read_from_header_when_older_year_comes_first():
    page = """CONSOLIDATED FINANCIAL STATEMENTS UNDER IFRS
Notes As at
March 31, 2025
As at
March 31, 2026
As at
March 31, 2026
Convenience translation into U.S. Dollar in millions
TOTAL ASSETS 1,286,520 1,419,262 15,127
"""
    got = extract.statement_rows(1, page, "total assets", 2026, 2026)
    assert [c.value for c in got] == [1419262]


def test_column_years_from_one_line_header_with_two_scopes():
    page = """Consolidated Standalone
31 March 2026 31 March 2025 31 March 2026 31 March 2025
Revenue from Operations 158,796 142,300 94,671 92,710
"""
    got = extract.statement_rows(1, page, "revenue from operations", 2025, 2026)
    assert [c.value for c in got] == [142300]


def test_unit_and_scope_of_page():
    assert extract.page_unit(PL) == "million"
    assert extract.page_unit("( in crores)\nTotal 1") == "crore"
    assert extract.page_scope(PL) == "consolidated"
    assert extract.page_scope("Standalone balance sheet") == "standalone"
    assert extract.page_scope("no scope here") is None


def test_dividend_kind_year_and_face_value():
    text = ("The Board is pleased to recommend a final dividend of ` 62 per equity share of ` 10 each for "
            "the financial year ended 31 March 2026. The Board had proposed the final dividend of ` 57 per "
            "share for the year ended 31 March 2025 which was approved.")
    got = {c.value: c.score for c in extract.dividends(1, text, "final", 2026)}
    assert 10 not in got  # face value
    assert got[62] > got[57]


def test_dividend_does_not_span_two_dividends():
    text = ("This brings the total dividend for the year to INR 40 including an interim dividend of INR 22 "
            "per equity share. For the previous year, the total dividend was INR 35 per share.")
    got = {c.value: c.score for c in extract.dividends(1, text, "total", 2026)}
    assert 40 not in got  # "INR 40 including ..." is not followed by "per share"
    assert got[22] < 1  # an interim dividend, not the total
    assert got[35] < 1  # previous year


def test_dividend_with_amount_after_per_share():
    text = "The cash dividends paid per equity share were I 11 (I 5 declared on July 17, 2025)."
    assert [c.value for c in extract.dividends(1, text, "total", 2026)] == [11]


def test_auditor_firm_near_statutory_auditors():
    text = ("the re-appointment of M/s B S R & Co. LLP, Chartered Accountants (Firm Registration No. "
            "101248W/W-100022), as the Statutory Auditors of the Company")
    assert [c.value for c in extract.auditors(1, text)] == ["B S R & Co. LLP"]


def test_people_with_titles_din_and_bridges():
    text = ("Mr. Nitin Rakesh (DIN: 00042261) as Chief Executive Officer and Managing Director. "
            "Mr. Aravind Viswanathan, Chief Financial Officer; and Mr. Mayank Verma, Company Secretary. "
            "Shri Sandeep Batra Chief Financial Officer. "
            "Srinivas Pallia(2) Chief Executive Officer and Managing Director")
    assert [c.value for c in extract.people(1, text, "chief executive officer")] == ["Nitin Rakesh", "Srinivas Pallia"]
    assert [c.value for c in extract.people(1, text, "chief financial officer")] == ["Aravind Viswanathan", "Sandeep Batra"]
    assert [c.value for c in extract.people(1, text, "company secretary")] == ["Mayank Verma"]


def test_joint_managing_director_is_not_the_managing_director():
    text = "Shri Sudhanshu Vats Managing Director. Shri Kavinder Singh Joint Managing Director."
    role = r"(?<!joint )(?<!deputy )managing director"
    assert [c.value for c in extract.people(1, text, role)] == ["Sudhanshu Vats"]
