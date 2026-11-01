Intermediate section: Complexity and duplication
Field	Value
Author	Xia Xiaoxue
Operating system	Windows
Python	3.12.10
Analyzed commit	aef7428e
Date	2026-11-01
Test type	TT-4 Complexity and duplication analysis


1. Tools and versions
Tool	Version
radon	6.0.1
pylint (duplicate-code check only)	4.1.3


2. Commands run
python -m radon cc -s -a pptx2md 2>&1 | Out-File -Encoding utf8 analysis\raw\complexity\radon-cc.txt
python -m radon cc -s -n C pptx2md 2>&1 | Out-File -Encoding utf8 analysis\raw\complexity\radon-hotspots.txt
python -m radon mi -s pptx2md 2>&1 | Out-File -Encoding utf8 analysis\raw\complexity\radon-mi.txt
python -m radon raw -s pptx2md 2>&1 | Out-File -Encoding utf8 analysis\raw\complexity\radon-raw.txt
python -m pylint --disable=all --enable=duplicate-code pptx2md 2>&1 | Out-File -Encoding utf8 analysis\raw\complexity\duplicates.txt

Raw outputs: analysis/raw/complexity/. All tools were run with default settings on all 10 Python files of the pptx2md package. The duplicate-code check uses pylint's default threshold (4 similar lines). The pylint score printed by that run (9.99/10) is not meaningful, because only one check was enabled; the score of the full lint run is in the lint section.



3. First full-run results

Severity mapping used in this section: cyclomatic complexity grade D or C (hotspot) = Medium; a module with a maintainability index close to the grade boundary = Low; a duplicated block = Low.

3.1 Cyclomatic complexity (radon cc)

radon analyzed 122 blocks (classes, functions and methods). The average complexity is A (2.66).

Grade	Complexity	Blocks	Share
A	1-5	106	86.9%
B	6-10	11	9.0%
C	11-20	4	3.3%
D	21-30	1	0.8%
E	31-40	0	0%
F	41 and above	0	0%

Hotspots (grade C or worse): 5 blocks in 3 files.

File	Block (line)	Grade (complexity)
outputter.py	Formatter.output (33)	D (27)
multi_column.py	assign_shapes (146)	C (16)
parser.py	process_shapes (210)	C (14)
outputter.py	QuartoFormatter.output (300)	C (12)
parser.py	parse (241)	C (12)
3.2 Maintainability index (radon mi)

All 10 modules reach grade A (index above 19).

Module	Maintainability index
entry.py	100.00
image.py	100.00
log.py	100.00
types.py	100.00
__init__.py	100.00
__main__.py	77.03
utils.py	63.43
multi_column.py	43.23
parser.py	33.95
outputter.py	20.19

outputter.py is only 1.19 points above the grade B boundary (19) and is the weakest module.

3.3 Size metrics (radon raw, total over all modules)
Metric	Value
Lines of code (LOC)	1469
Logical lines (LLOC)	988
Source lines (SLOC)	983
Comment lines	161
Single-line comments	175
Multi-line strings (docstrings)	3
Blank lines	308
Comments as share of LOC	11%
Comments as share of SLOC	16%
3.4 Duplication (pylint duplicate-code, R0801)

One duplicated block was found: 8 lines in 2 files.

Location 1	Location 2	Lines	Content
multi_column.py lines 110-118	parser.py lines 197-205	8	A loop that walks over shapes, calls ungroup_shapes recursively for group shapes and collects the others in a list, with a broad except Exception

Counting both copies, 16 of the 983 source lines (about 1.6%) are duplicated.



4. Preliminary findings
#	File:line	Finding	Severity	Likely false positive?
1	outputter.py:33	Formatter.output has cyclomatic complexity 27 (grade D), the highest in the project	Medium	No
2	multi_column.py:146	assign_shapes has complexity 16 (grade C)	Medium	No
3	parser.py:210	process_shapes has complexity 14 (grade C)	Medium	No
4	outputter.py:300	QuartoFormatter.output has complexity 12 (grade C)	Medium	No
5	parser.py:241	parse has complexity 12 (grade C)	Medium	No
6	outputter.py	Lowest maintainability index (20.19), only just above the grade B boundary	Low	No
7	multi_column.py:110-118, parser.py:197-205	8 duplicated lines (shape-ungrouping loop) in two modules	Low	No
Observations
The code base is simple on average: 87% of the blocks are grade A, and no block reaches grade E or F.
The complexity problems are concentrated in three modules: outputter.py, parser.py and multi_column.py. The same three modules also hold 72% of the pylint findings (162 of 225, lint section) and 100 of the 110 mypy errors (types section), so the tools agree on where the quality problems are.
The hotspots overlap with findings of the other tools: the raised tuples in multi_column.py (lines 166, 201, 205, pylint E0702) are consistent with lying inside assign_shapes (starts at line 146); the bare except at parser.py:235 lies in process_shapes (lines 210-240); the mypy errors at outputter.py:41-71 and outputter.py:318, 329 fall into the two output methods. This is to be confirmed in the final stage.
The only duplicated block is the shape-ungrouping loop, which exists in two modules and could move into a shared helper in utils.py.
Comments make up about 11% of the lines, which is moderate; the lint section reports 84 missing docstrings.


5. Remaining work (for the final report)
List the 11 grade B blocks from radon-cc.txt and decide whether any deserves a mention
Read each of the 5 hotspots and explain what makes it complex (number of branches, nesting, mixed responsibilities)
Confirm the overlap of the hotspots with the lint and mypy findings by checking line ranges
Report size and maintainability per module in a final table
Re-run the duplicate-code check with a lower threshold (for example 3 lines) to see whether smaller duplicated blocks exist
Write recommendations (split Formatter.output, move the shared loop into a helper)


6. Effort so far
Issue	Estimate	Actual so far
Complexity: first analysis run	6 h	<6> h

