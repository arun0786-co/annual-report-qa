# Annual report question answering, with page citations

Ask a question about an Indian company's annual report and get the figure or name, together
with the PDF pages where the report states it:

```
$ python -m arqa ask "What was Wipro's consolidated revenue from operations for FY2026?"
926,240 million
pages 284 of wipro-fy26
evidence: Revenue from operations 22 926,240 890,884
```

The corpus is four FY2025-26 annual reports, 1,630 pages in all: Wipro, Mphasis, Persistent
Systems and Pidilite Industries. An eval set of 60 questions has answers and gold pages that
I checked by hand. It measures retrieval and answers separately, with a development split and
two held-out splits.

The pipeline runs offline and has one dependency, a PDF text extractor. Every answer is text
copied from a page, so a citation always points to a page that says it.

## Results

Final code, all 60 questions:

| retrieval | hit@1 | hit@3 | hit@5 | hit@10 | MRR@10 | answer accuracy | citations on a gold page |
|---|---|---|---|---|---|---|---|
| BM25 on the question | 0.32 | 0.63 | 0.75 | 0.88 | 0.51 | 0.65 | 0.96 |
| + metric vocabulary | 0.58 | 0.88 | 0.97 | 1.00 | 0.75 | 0.98 | 1.00 |
| + re-ranking by page structure | **0.97** | 0.98 | 0.98 | 1.00 | 0.97 | **1.00** | 1.00 |

The final code answers all 60 correctly, but only the first run on each held-out split counts
as an unbiased estimate, because I fixed what those runs got wrong:

| split | report | questions | used for | answer accuracy, first run | after fixes |
|---|---|---|---|---|---|
| dev | Wipro | 15 | building the system | 15/15 by the end | 15/15 |
| test | Mphasis, Persistent | 30 | held out, run once | **28/30** | 30/30 |
| test2 | Pidilite (another sector, in crore) | 15 | held out, added after the test fixes | **13/15** | 15/15 |

The first-run reports are in `results/first_run_test.md` and `results/first_run_test2.md`,
each with the commit it ran on. The misses in those runs, and the fixes:

| run | question | went wrong | fix |
|---|---|---|---|
| test | Mphasis final dividend | returned last year's 57: the sentence also carried "31 March 2026" from a table caption | take the year from the clause after the amount ("for the year ended 31 March 2025") |
| test | Persistent total dividend | returned the interim 22: one match ran across two dividends in one sentence | a match may not cross another "dividend"; the kind is the word just before it |
| test2 | Pidilite profit, "FY2025-26" | read as fiscal 2025 | match the year range before "FY2025" |
| test2 | Pidilite CEO | no answer: Pidilite has no CEO title | fall back to Managing Director, never Joint MD |

The test2 CEO miss returned no answer rather than a wrong name, which is the failure to
prefer.

## How it works

1. **Pages.** Each PDF is split into pages with pypdfium2 and cached as JSONL. Citations are
   1-based PDF page numbers, which is what a viewer jumps to.
2. **Question.** A parser finds:
   - the company, from aliases in `reports.toml`;
   - the metric, one of 13 (see below);
   - the scope, consolidated unless the question says standalone;
   - the fiscal year: "FY26", "FY2025-26", "fiscal 2026", "31 March 2026", or "previous year".
3. **Retrieval.** BM25 (k1 1.2, b 0.75) over pages, written from scratch. Two additions:
   - the query gains the words the report itself uses for the metric ("revenue from operations
     statement of profit and loss");
   - the top 40 pages are re-ranked: a page gains score if it has a row for the metric followed
     only by numbers, and if its scope matches. It loses score if its scope is the other one,
     or if it is an IFRS restatement. Indian statutory accounts are under Ind AS, and Wipro
     prints both, with different totals.
4. **Extraction** from the top 10 pages:
   - **Statement rows.** The label, an optional note number (including decimal notes like
     27.1), then one value per column. The column order is read from the dates above the
     row, so Wipro's IFRS pages, which print 2025 before 2026 plus a dollar column, still
     give the right year. If no dates are found, the first column is taken as the current
     year.
   - **Dividends.** Final, interim or total, from the word just before "dividend". Sentences
     about another year or the previous year are marked down. "Per equity share of ₹10"
     (a face value) is not taken as a dividend.
   - **Auditors.** The firm name ending in LLP nearest to "statutory auditor".
   - **People.** A name next to the role title, allowing for Mr, Ms, Shri and Smt,
     "(DIN: …)", and "Executive Director and". Several pages usually name the same person,
     so candidates vote, weighted by page rank.
5. **Citations.** The pages where the chosen value was found, up to three.

Supported metrics:

- statement rows: revenue from operations, profit for the year, basic EPS, other income,
  employee benefits expense, total assets, cash and cash equivalents, total equity;
- dividend per share;
- statutory auditor;
- CEO, CFO and company secretary.

Anything else gets the best-matching sentence from the top page, and no value.

## The eval set

`eval/questions.jsonl` has 60 questions, 15 per report, phrased the way an analyst would ask
them. Each has an answer and a list of gold pages:

- **Numbers:** every page where that exact value appears as that item. I found them by
  searching the extracted text, then checked the context, and checked the statement pages
  against rendered page images. A number counts as correct within 0.01%, so a highlights
  table that rounds 158,796.47 to 158,796 still counts.
- **Names:** every page that has the name and the role together. A name counts as correct if
  it matches, or if one contains the other and has at least two words ("M. Sanaulla Khan"
  for "Sanaulla Khan").
- **Retrieval** is scored on the first gold page in the top 10 (hit@k, MRR@10).
- **Citation accuracy** is the share of answers whose cited pages are all gold pages.

## Run it

```
uv venv && uv pip install -e ".[dev]"
python -m arqa fetch          # downloads the four PDFs (about 50 MB) and checks their hashes
python -m arqa eval           # writes results/eval.md
python -m arqa facts          # key figures for every report, with pages: results/facts.md
python -m arqa ask "Who is the CFO of Mphasis?"
pytest
```

The PDFs are not in the repository. `reports.toml` has each URL and SHA-256. The end-to-end
test runs only when the PDFs are present; CI runs the other 39 tests.

## Limits

- **Format.** Rows are read from the PDF's text lines. A statement whose text comes out in
  columns rather than rows would need table detection, which I have not built.
- **Scope of questions.** One report per question, for the fiscal year of the report or the
  one before. No comparisons across companies, and no derived figures such as margins or
  growth.
- **Coverage.** The 13 metrics are hand-written patterns. A new kind of question needs a new
  pattern and new eval questions.
- **Missing companies.** Infosys and TCS were left out because their sites refuse automated
  downloads. Banks were left out because their statements use different line items (interest
  earned, not revenue from operations).

## Sources

- Wipro Integrated Annual Report 2025-26:
  <https://www.wipro.com/content/dam/nexus/en/investor/annual-reports/2025-2026/Integrated-annual-report-2025-26.pdf>
- Mphasis Annual Report 2026:
  <https://www.mphasis.com/content/dam/mphasis-com/global/en/investors/annual-reports/2026/mphasis-annual-report-2026.pdf>
- Persistent Systems Annual Report 2025-26:
  <https://www.persistent.com/wp-content/uploads/2026/07/persistent-annual-report-2026.pdf>
- Pidilite Industries Annual Report 2025-26:
  <https://www.pidilite.com/content/dam/pidilitecorporatewebsite/financial/annual-reports/annual-report-2025-26.pdf>
- BM25: S. Robertson and H. Zaragoza, "The Probabilistic Relevance Framework: BM25 and
  Beyond", Foundations and Trends in Information Retrieval 3(4), 2009.
