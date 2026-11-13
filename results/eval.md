# Evaluation

## dev (15 questions)

| retrieval | hit@1 | hit@3 | hit@5 | hit@10 | MRR@10 | answer accuracy | citations on a gold page |
|---|---|---|---|---|---|---|---|
| bm25 | 0.27 | 0.47 | 0.60 | 0.80 | 0.41 | 0.53 | 0.82 |
| bm25+expand | 0.47 | 0.87 | 1.00 | 1.00 | 0.69 | 1.00 | 1.00 |
| bm25+expand+rerank | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 |

## test (30 questions)

| retrieval | hit@1 | hit@3 | hit@5 | hit@10 | MRR@10 | answer accuracy | citations on a gold page |
|---|---|---|---|---|---|---|---|
| bm25 | 0.33 | 0.67 | 0.80 | 0.93 | 0.54 | 0.70 | 1.00 |
| bm25+expand | 0.57 | 0.87 | 0.97 | 1.00 | 0.73 | 0.97 | 1.00 |
| bm25+expand+rerank | 0.93 | 0.97 | 0.97 | 1.00 | 0.95 | 1.00 | 1.00 |

## test2 (15 questions)

| retrieval | hit@1 | hit@3 | hit@5 | hit@10 | MRR@10 | answer accuracy | citations on a gold page |
|---|---|---|---|---|---|---|---|
| bm25 | 0.33 | 0.73 | 0.80 | 0.87 | 0.55 | 0.67 | 1.00 |
| bm25+expand | 0.73 | 0.93 | 0.93 | 1.00 | 0.84 | 1.00 | 1.00 |
| bm25+expand+rerank | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 |

## all (60 questions)

| retrieval | hit@1 | hit@3 | hit@5 | hit@10 | MRR@10 | answer accuracy | citations on a gold page |
|---|---|---|---|---|---|---|---|
| bm25 | 0.32 | 0.63 | 0.75 | 0.88 | 0.51 | 0.65 | 0.96 |
| bm25+expand | 0.58 | 0.88 | 0.97 | 1.00 | 0.75 | 0.98 | 1.00 |
| bm25+expand+rerank | 0.97 | 0.98 | 0.98 | 1.00 | 0.97 | 1.00 | 1.00 |

## Per question (bm25+expand+rerank)

| id | question | gold | answer | cited pages | first gold page in ranking |
|---|---|---|---|---|---|
| w01 | What was Wipro's consolidated revenue from operations for FY2026? | 926240 | 926240.0 | 284 | 1 |
| w02 | What was Wipro's standalone revenue from operations in fiscal 2026? | 713451 | 713451.0 | 178 | 1 |
| w03 | What was Wipro's consolidated profit for the year ended March 31, 2026? | 132655 | 132655.0 | 284, 361, 397 | 1 |
| w04 | What was Wipro's consolidated revenue in FY2025? | 890884 | 890884.0 | 284 | 1 |
| w05 | What was Wipro's basic earnings per share on a consolidated basis for FY2026? | 12.6 | 12.6 | 356, 285, 464 | 1 |
| w06 | What were Wipro's total consolidated assets at March 31, 2026? | 1414077 | 1414077.0 | 282 | 1 |
| w07 | How much cash and cash equivalents did Wipro hold on a consolidated basis at the end of FY2026? | 105555 | 105555.0 | 336, 282, 434 | 1 |
| w08 | What was Wipro's consolidated employee benefits expense in FY2026? | 555855 | 555855.0 | 284 | 1 |
| w09 | What was Wipro's consolidated other income for FY2026? | 38737 | 38737.0 | 284 | 1 |
| w10 | What was Wipro's total consolidated equity at March 31, 2026? | 882692 | 882692.0 | 282 | 1 |
| w11 | Who are Wipro's statutory auditors? | Deloitte Haskins & Sells LLP | Deloitte Haskins & Sells LLP | 109 | 1 |
| w12 | Who is the CEO of Wipro? | Srinivas Pallia | Srinivas Pallia | 103, 255, 480 | 1 |
| w13 | Who is Wipro's chief financial officer? | Aparna Iyer | Aparna Iyer | 103, 114, 145 | 1 |
| w14 | Who is the company secretary of Wipro? | Sanaulla Khan | M. Sanaulla Khan | 103, 255, 114 | 1 |
| w15 | What total dividend per share did Wipro declare for FY2026? | 11 | 11.0 | 358, 242, 44 | 1 |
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
| m15 | What final dividend per share has the Mphasis board recommended for FY2026? | 62 | 62.0 | 31, 239, 176 | 3 |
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
| p15 | What total dividend per share did Persistent declare for FY2026? | 40 | 40.0 | 81, 82, 7 | 7 |
| d01 | What was Pidilite Industries' consolidated revenue from operations in FY2026? | 14600.83 | 14600.83 | 251 | 1 |
| d02 | How much revenue from operations did Pidilite report on a standalone basis for the year ended 31 March 2026? | 13487.59 | 13487.59 | 163 | 1 |
| d03 | What was Pidilite's consolidated profit for the year for FY2025-26? | 2470.72 | 2470.72 | 251 | 1 |
| d04 | What was Pidilite's consolidated revenue from operations in the previous year? | 13140.31 | 13140.31 | 251 | 1 |
| d05 | What basic EPS did Pidilite report on a consolidated basis for FY26? | 24.07 | 24.07 | 251 | 1 |
| d06 | What were Pidilite's consolidated total assets as at 31 March 2026? | 15432.89 | 15432.89 | 250, 298 | 1 |
| d07 | How much cash and cash equivalents did Pidilite have on its consolidated balance sheet at 31 March 2026? | 232.49 | 232.49 | 279, 301 | 1 |
| d08 | What was Pidilite's consolidated employee benefits expense for FY2026? | 1941.22 | 1941.22 | 251 | 1 |
| d09 | How much other income did Pidilite earn on a consolidated basis in FY2026? | 266.18 | 266.18 | 251 | 1 |
| d10 | What was Pidilite's total equity on a consolidated basis at 31 March 2026? | 11048.65 | 11048.65 | 250 | 1 |
| d11 | Who are the statutory auditors of Pidilite? | B S R & Co. LLP | B S R & Co. LLP | 75, 235 | 1 |
| d12 | Who is the CEO of Pidilite? | Sudhanshu Vats | Sudhanshu Vats | 107, 236 | 1 |
| d13 | Who is Pidilite's CFO? | Sandeep Batra | Sandeep Batra | 109 | 1 |
| d14 | Who is the company secretary of Pidilite? | Manisha Shetty | Manisha Shetty | 109, 232, 231 | 1 |
| d15 | What final dividend per share did Pidilite's board declare for FY2026? | 11.5 | 11.5 | 188, 281, 326 | 1 |
