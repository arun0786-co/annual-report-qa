# Evaluation, first run on the test2 split (Pidilite)

Run once on frozen code (commit cf4d6f2), before any change made in response to these results.

## test2 (15 questions)

| retrieval | hit@1 | hit@3 | hit@5 | hit@10 | MRR@10 | answer accuracy | citations on a gold page |
|---|---|---|---|---|---|---|---|
| bm25 | 0.33 | 0.73 | 0.80 | 0.87 | 0.55 | 0.60 | 1.00 |
| bm25+expand | 0.73 | 0.93 | 0.93 | 1.00 | 0.84 | 0.87 | 1.00 |
| bm25+expand+rerank | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 0.87 | 1.00 |

## all (15 questions)

| retrieval | hit@1 | hit@3 | hit@5 | hit@10 | MRR@10 | answer accuracy | citations on a gold page |
|---|---|---|---|---|---|---|---|
| bm25 | 0.33 | 0.73 | 0.80 | 0.87 | 0.55 | 0.60 | 1.00 |
| bm25+expand | 0.73 | 0.93 | 0.93 | 1.00 | 0.84 | 0.87 | 1.00 |
| bm25+expand+rerank | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 0.87 | 1.00 |

## Per question (bm25+expand+rerank)

| id | question | gold | answer | cited pages | first gold page in ranking |
|---|---|---|---|---|---|
| d01 | What was Pidilite Industries' consolidated revenue from operations in FY2026? | 14600.83 | 14600.83 | 251 | 1 |
| d02 | How much revenue from operations did Pidilite report on a standalone basis for the year ended 31 March 2026? | 13487.59 | 13487.59 | 163 | 1 |
| d03 | What was Pidilite's consolidated profit for the year for FY2025-26? | 2470.72 | 2096.17 (wrong) | 251 | 1 |
| d04 | What was Pidilite's consolidated revenue from operations in the previous year? | 13140.31 | 13140.31 | 251 | 1 |
| d05 | What basic EPS did Pidilite report on a consolidated basis for FY26? | 24.07 | 24.07 | 251 | 1 |
| d06 | What were Pidilite's consolidated total assets as at 31 March 2026? | 15432.89 | 15432.89 | 250, 298 | 1 |
| d07 | How much cash and cash equivalents did Pidilite have on its consolidated balance sheet at 31 March 2026? | 232.49 | 232.49 | 279, 301 | 1 |
| d08 | What was Pidilite's consolidated employee benefits expense for FY2026? | 1941.22 | 1941.22 | 251 | 1 |
| d09 | How much other income did Pidilite earn on a consolidated basis in FY2026? | 266.18 | 266.18 | 251 | 1 |
| d10 | What was Pidilite's total equity on a consolidated basis at 31 March 2026? | 11048.65 | 11048.65 | 250 | 1 |
| d11 | Who are the statutory auditors of Pidilite? | B S R & Co. LLP | B S R & Co. LLP | 75, 235 | 1 |
| d12 | Who is the CEO of Pidilite? | Sudhanshu Vats | None (wrong) |  | 1 |
| d13 | Who is Pidilite's CFO? | Sandeep Batra | Shri Sandeep Batra | 109 | 1 |
| d14 | Who is the company secretary of Pidilite? | Manisha Shetty | Manisha Shetty | 109, 232, 231 | 1 |
| d15 | What final dividend per share did Pidilite's board declare for FY2026? | 11.5 | 11.5 | 188, 281, 326 | 1 |
