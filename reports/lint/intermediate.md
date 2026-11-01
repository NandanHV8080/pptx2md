Intermediate section: Lint
Field	Value
Author	Nandan Hanumanthappa Veena
Operating system	Windows
Python	3.12.10
Analyzed commit	aef7428e
Date	2026-11-01
Test type	TT-1 Style and linting analysis

1. Tools and versions
Tool	Version
pylint	4.1.3 (astroid 4.3.4)
flake8	7.5.0 (pycodestyle 2.15.0, pyflakes 4.1.0, mccabe 0.7.0)

2. Commands run
python -m pylint pptx2md --reports=y 2>&1 | Out-File -Encoding utf8 analysis\raw\lint\pylint.txt
python -m flake8 pptx2md --count --statistics 2>&1 | Out-File -Encoding utf8 analysis\raw\lint\flake8.txt

Raw outputs: analysis/raw/lint/pylint.txt and analysis/raw/lint/flake8.txt.

Both tools were run with default settings on all 10 Python files of the pptx2md package. No line-length setting was found in pyproject.toml, so the default limits apply (79 characters for flake8, 100 characters for pylint).

3. First full-run results

Severity mapping used in this section: pylint E = High, W = Medium, R and C = Low; flake8 E722 = Medium, all other flake8 codes = Low. The 11 pylint errors were checked by hand (section 4); the 7 that turned out to be false positives are counted as Info.

Tool	Total findings	Critical	High	Medium	Low	Info
pylint (score 6.94/10)	225	0	4	36	178	7
flake8	110	0	0	8	102	0
pylint findings per category
Category	Count
C convention	154
R refactor	24
W warning	36
E error	11
F fatal	0
pylint findings per message (top 10 of 35 distinct messages)
Message ID	Name	Count
C0116	missing-function-docstring	54
C0301	line-too-long	39
C0115	missing-class-docstring	20
C0114	missing-module-docstring	10
C0325	superfluous-parens	10
W1203	logging-fstring-interpolation	10
C0209	consider-using-f-string	9
C0103	invalid-name	8
W0702	bare-except	7
R1734	use-list-literal	6
pylint findings per file
File	Findings
multi_column.py	57
parser.py	55
outputter.py	50
types.py	23
utils.py	14
main.py	12
entry.py	6
log.py	4
image.py	3
init.py	1
flake8 findings per rule
Rule	Meaning	Count
E501	Line too long (> 79 characters)	98
E722	Bare except	8
E731	Lambda assigned to a name	2
E131	Continuation line misaligned	1
W291	Trailing whitespace	1

4. Preliminary findings
4.1 The 11 pylint errors (category E), verified by reading the code
Message	File:line	Count	Result	Severity
E0702 raising-bad-type	multi_column.py:166, 201, 205	3	True positive. The code raise (ValueError, "...") raises a tuple because of the parentheses. Python then fails with a TypeError instead of raising the intended ValueError, so the error message is lost. Correct form: raise ValueError("...").	High
E0601 used-before-assignment	parser.py:173	1	True positive. Image is imported from PIL at module level (line 23), but the local import from wand.image import Image (line 176) makes Image a local variable of the whole function. Image.open(...) on line 173 therefore fails with UnboundLocalError, which the surrounding except Exception catches. The PIL conversion path for .wmf images can never succeed, and the code always falls through to the wand fallback.	High
E0401 import-error	image.py:33, parser.py:176	2	False positive. Lazy imports of the optional library wand, which is declared in pyproject.toml (line 26, next to development tools such as isort and pycln) but is not installed in the analysis environment.	Info
E1111 assignment-from-no-return	outputter.py:107, 110, 112, 114, 116	5	False positive. The base class Formatter defines get_accent, get_strong, get_colored, get_hyperlink and get_escaped as empty methods (pass, lines 130-143). The four subclasses (MarkdownFormatter, WikiFormatter, MadokoFormatter, QuartoFormatter) override all of them and return strings.	Info

Result: of the 11 pylint errors, 4 are true positives and 7 are false positives (false-positive rate 64% in this sample).

4.2 Other preliminary findings
#	File:line	Finding	Severity	Likely false positive?
1	parser.py:235, 250, 257; utils.py:70 (8 in total)	Bare except hides all errors, including unexpected ones (flake8 E722, pylint W0702)	Medium	No
2	entry.py:36 (2 in total)	open() without an explicit encoding (W1514)	Medium	No
3	entry.py:38, 51 (10 in total)	f-strings in logging calls (W1203)	Low	No
4	all modules	Missing module, class and function docstrings (84 in total: C0114 10, C0115 20, C0116 54)	Low	No
5	all modules	Lines longer than 79 characters (98 in flake8) and longer than 100 characters (39 in pylint)	Low	Depends on the project's own style, no limit is configured
4.3 Observations
72% of the pylint findings (162 of 225) are in three files: multi_column.py, parser.py and outputter.py.
The most valuable findings are the two real defects: the raised tuples in multi_column.py and the use of Image before assignment in parser.py. Both sit in error-handling or fallback code, which normal use rarely exercises, so they could stay hidden.
The bare except clauses (8 in flake8, 7 in pylint) are the main robustness problem.
Most remaining findings are style or documentation issues. The pylint score is 6.94/10.
The high false-positive rate among the E findings shows why every high-severity finding needs manual verification.

5. Remaining work (for the final report)
Classify all remaining pylint and flake8 findings by severity
Verify the W-category findings, in particular W0702, W0718 and W1514
Sample the Low findings for false positives and report the false-positive rate
Re-run pylint with wand installed to check that E0401 disappears
Write recommendations (fix the raised tuples and the Image name clash, replace bare except, set an explicit line-length limit)

6. Effort so far
Issue	Estimate	Actual so far
Lint: first analysis run	6 h

