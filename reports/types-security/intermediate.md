Intermediate section: Types and security
Field	Value
Author	Wang Yujie
Operating system	Windows
Python	3.12.10
Analyzed commit	aef7428e
Date	2026-11-01
Test types	TT-2 Type checking, TT-3 Basic security analysis


1. Tools and versions
Tool	Version
mypy	2.4.1 (compiled)
bandit	1.9.4


2. Commands run
python -m pip install -e .
python -m mypy pptx2md 2>&1 | Out-File -Encoding utf8 analysis\raw\types-security\mypy-default.txt
python -m bandit -r pptx2md -f txt -o analysis\raw\types-security\bandit.txt
python -m pip list --format=freeze | Out-File -Encoding utf8 analysis\raw\types-security\installed-packages.txt

Raw outputs: analysis/raw/types-security/. mypy was run in default mode on all 10 source files; strict mode follows in the final stage. The project's dependencies were installed before the run so that imports resolve. bandit scanned 1006 lines of code with default settings.



3. First full-run results
3.1 mypy (default mode)

mypy reported 110 errors in 7 of the 10 checked source files.

Error category	Count	Provisional severity
union-attr (attribute used on one member of a union type)	73	Medium
arg-type (argument of a different type than expected)	17	Medium
assignment (incompatible types in assignment)	4	Medium
valid-type (a function used as a type annotation)	3	Medium
import-untyped (third-party library without type information)	3	Info
list-item	2	Medium
import-not-found	2	Info
return-value	2	Medium
attr-defined	2	Medium
var-annotated	1	Medium
operator	1	Medium
Total	110	105 Medium, 5 Info

The provisional severity is by category only; it is refined in the final report after manual verification.

Errors per file:

File	Errors
outputter.py	83
parser.py	17
entry.py	4
multi_column.py	3
image.py	1
log.py	1
utils.py	1
init.py, main.py, types.py	0
3.2 bandit
Severity	Count
High	0
Medium	0
Low	1
Undefined	0
Total	1 (confidence: High)

The single finding is B110 (try, except, pass) at parser.py:235. No other insecure patterns were reported, for example no use of eval, exec, subprocess, hard-coded passwords or insecure temporary files.

3.3 Manual review of the declared dependencies (pyproject.toml)

License according to the LICENSE file: Apache License, Version 2.0, which matches section 1.6 of the test plan. However, the metadata in pyproject.toml says license = "MIT Licence". The project therefore contradicts itself; the LICENSE file is taken as authoritative.

Package	Declared constraint	Installed version	Group
python	>=3.10,<4	3.12.10	runtime
python-pptx	>=0.6.18	1.0.2	runtime
rapidfuzz	>=0.10.0	3.14.6	runtime
Pillow	>=6.0.0	13.0.0	runtime
tqdm	>=4	4.70.1	runtime
pydantic	^2.9.2	2.14.2	runtime
scipy	^1.14.1	1.18.1	runtime
numpy	^2.1.3	2.5.4	runtime
yapf	^0.43.0	not installed	development
isort	>=5.0.0	not installed	development
pycln	^2.4.0	not installed	development
wand	^0.6.13	not installed	development

Observation: several lower bounds are very loose (for example Pillow>=6.0.0, rapidfuzz>=0.10.0, tqdm>=4), so very old releases are allowed. This was not checked against a vulnerability database, because automated dependency scanning is outside this test plan.

4. Preliminary findings
#	File:line	Finding	Severity	Likely false positive?
1	parser.py:235	bandit B110: bare except followed by pass silently swallows every error. The same line is reported by flake8 (E722) and pylint (W0702), so three tools agree.	Medium (bandit rates it Low)	No
2	entry.py:46, 48	mypy assignment: a variable typed as WikiFormatter is assigned a QuartoFormatter and a MarkdownFormatter. The variable should be typed with the base class Formatter.	Medium	No
3	utils.py:56, multi_column.py:210, parser.py:241	mypy valid-type: the function pptx.api.Presentation is used as a type annotation instead of the class. This is an incorrect annotation.	Medium	No
4	multi_column.py:216, parser.py:244	mypy attr-defined (slide_width, slides): follow-on errors caused by finding 3, because mypy does not know the type of the object	Info	Yes: the attributes exist, the cause is the wrong annotation
5	parser.py:159, 160	mypy operator and list-item: the / operator is applied to a value that may be None, and Path objects are put into a list that expects strings	Medium	To be verified: the None case could be a real defect
6	outputter.py (73 union-attr and 17 arg-type errors in total, e.g. lines 41, 43, 51-54, 65-71)	Attributes such as content, level, elements are accessed on a union of element or slide classes without narrowing the type, and the results are passed to functions that expect narrower types	Medium	To be verified: if the code checks the element type before the access, these are false positives at runtime, but they still show a design weakness
7	parser.py:144, 238	mypy return-value: list[ListItemElement] is returned where a list of a wider union is expected (lists are invariant in mypy)	Low	Probably yes: harmless at runtime
8	log.py:18, parser.py:28, multi_column.py:24, image.py:33, parser.py:176	import-untyped (tqdm, scipy.optimize) and import-not-found (wand.image, a development-only dependency): third-party libraries without type information or not installed	Info	Yes: not an error in the project code
9	pyproject.toml	Loose lower bounds in the declared dependencies	Low	No
10	pyproject.toml vs. LICENSE	License metadata says "MIT Licence", the LICENSE file contains the Apache License 2.0	Low	No
Observations
66% of the mypy errors (73 of 110) are union-attr, and 75% of all errors (83 of 110) are in a single file, outputter.py. They point to one root cause: the code uses union types for slides and elements, and mypy cannot tell which member is present at each access.
Another 5 errors come from third-party libraries and say nothing about the project's own code.
Both the wand import problem (pylint E0401 in the lint section) and the bare except at parser.py:235 are reported by more than one tool, which raises confidence in them.
The security result is clean apart from one Low finding: bandit found no use of dangerous functions in 1006 lines of code. According to the test plan (risk PD-3), a clean result is reported as a finding in its own right.

5. Remaining work (for the final report)
Run mypy in strict mode and compare with the default result
Read outputter.py (union narrowing) and parser.py:159-160 to decide which mypy errors are real defects and which are false positives
Classify all mypy errors and the bandit finding; verify high-severity findings by hand and report the false-positive rate
Report the share of errors caused by third-party typing
Write recommendations (correct the Presentation annotation, type the formatter variable as Formatter, narrow the unions, replace the bare except)

6. Effort so far
Issue	Estimate	Actual so far
Types and security: first analysis run	8 h	<5> h

