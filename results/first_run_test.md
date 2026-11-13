# Evaluation, first run on the test split

Run once on frozen code (commit 1ac934f), before any change made in response to these results.

## test (30 questions)

| retrieval | hit@1 | hit@3 | hit@5 | hit@10 | MRR@10 | answer accuracy | citations on a gold page |
|---|---|---|---|---|---|---|---|
| bm25 | 0.33 | 0.67 | 0.80 | 0.93 | 0.54 | 0.63 | 0.92 |
| bm25+expand | 0.57 | 0.87 | 0.97 | 1.00 | 0.73 | 0.90 | 0.93 |
| bm25+expand+rerank | 0.93 | 0.97 | 0.97 | 1.00 | 0.95 | 0.93 | 0.93 |

## all (30 questions)

| retrieval | hit@1 | hit@3 | hit@5 | hit@10 | MRR@10 | answer accuracy | citations on a gold page |
|---|---|---|---|---|---|---|---|
| bm25 | 0.33 | 0.67 | 0.80 | 0.93 | 0.54 | 0.63 | 0.92 |
| bm25+expand | 0.57 | 0.87 | 0.97 | 1.00 | 0.73 | 0.90 | 0.93 |
| bm25+expand+rerank | 0.93 | 0.97 | 0.97 | 1.00 | 0.95 | 0.93 | 0.93 |

## Per question (bm25+expand+rerank)

| id | question | gold | answer | cited pages | first gold page in ranking |
|---|---|---|---|---|---|
| m01 | What was Mphasis's consolidated revenue from operations in FY26? | 158796.47 | 158796.47 | 116 | 1 |
| m02 | What was Mphasis's standalone revenue for the year ended 31 March 2026? | 94671.23 | 94671.23 | 188 | 1 |
| m03 | What was Mphasis's consolidated profit for the year in FY2026? | 18626.02 | 18626.02 | 116 | 1 |
| m04 | What was Mphasis's consolidated revenue in the previous year, FY2025? | 142299.87 | 142299.87 | 116 | 1 |
| m05 | What was Mphasis's consolidated basic EPS for FY2026? | 97.82 | 97.82 | 159, 116, 29 | 1 |
| m06 | What were Mphasis's total assets on a consolidated basis at 31 March 2026? | 177819.24 | 177819.24 | 114 | 1 |
| m07 | How much cash and cash equivalents did Mphasis have on a consolidated basis at 31 March 2026? | 11229.22 | 11229.22 | 114, 169, 172 | 1 |
| m08 | What was Mphasis's consolidated employee benefits expense for FY2026? | 89187.1 | 89187.1 | 116 | 1 |
| m09 | What was Mphasis's consolidated other income in FY2026? | 3258.9 | 3258.9 | 116, 165 | 1 |
| m10 | What was the total equity of Mphasis on a consolidated basis at the end of FY2026? | 107437.12 | 107437.12 | 115 | 1 |
| m11 | Which firm is Mphasis's statutory auditor? | B S R & Co. LLP | B S R & Co. LLP | 34 | 1 |
| m12 | Who is the chief executive officer of Mphasis? | Nitin Rakesh | Nitin Rakesh | 92, 226, 34 | 1 |
| m13 | Who is the CFO of Mphasis? | Aravind Viswanathan | Aravind Viswanathan | 34, 82, 226 | 1 |
| m14 | Who is Mphasis's company secretary? | Mayank Verma | Mayank Verma | 34, 82, 226 | 1 |
| m15 | What final dividend per share has the Mphasis board recommended for FY2026? | 62 | 57.0 (wrong) | 215, 150 | 3 |
| p01 | What was Persistent Systems' consolidated revenue from operations for FY2026? | 147484.49 | 147484.49 | 307 | 1 |
| p02 | What was Persistent's standalone revenue from operations in FY26? | 144279.59 | 144279.59 | 417 | 1 |
| p03 | What was Persistent's consolidated net profit for the year ended March 31, 2026? | 18651.2 | 18651.2 | 266, 307, 312 | 1 |
| p04 | What was Persistent's consolidated revenue in FY2025? | 119387.17 | 119387.17 | 307 | 1 |
| p05 | What was Persistent's basic EPS on a consolidated basis for FY2026? | 119.74 | 119.74 | 307 | 1 |
| p06 | What were Persistent's total consolidated assets at March 31, 2026? | 113765.44 | 113765.44 | 305 | 1 |
| p07 | What were Persistent's consolidated cash and cash equivalents at the end of FY2026? | 10749.15 | 10749.15 | 309, 305, 269 | 1 |
| p08 | What was Persistent's consolidated employee benefits expense in FY2026? | 79495.42 | 79495.42 | 307 | 1 |
| p09 | What was Persistent's consolidated other income for FY2026? | 1804.26 | 1804.26 | 307, 71 | 1 |
| p10 | What was Persistent's total consolidated equity at March 31, 2026? | 78378.55 | 78378.55 | 379 | 1 |
| p11 | Who is the statutory auditor of Persistent Systems? | B S R & Co. LLP | B S R & Co. LLP | 87, 104 | 1 |
| p12 | Who is the CEO of Persistent Systems? | Sandeep Kalra | Sandeep Kalra | 145, 132, 110 | 1 |
| p13 | Who is Persistent's chief financial officer? | Vinit Teredesai | Vinit Teredesai | 110, 481, 388 | 1 |
| p14 | Who is the company secretary of Persistent Systems? | Amit Atre | Amit Atre | 110, 481, 388 | 1 |
| p15 | What total dividend per share did Persistent declare for FY2026? | 40 | 22.0 (wrong) | 275, 168, 455 | 7 |
