ntermediate Report: Static Code Analysis of pptx2md

[[TOC]]

Document Information
Field	Value
Unique document identifier	FOXTROT-IR-2026-001
Title	Intermediate Report: Static Code Analysis of pptx2md
Date	2026-11-01
Author	Nandan Hanumanthappa Veena (team leader)
Approver	Dr. Beszédes Árpád, course instructor
Team	Foxtrot
Related test plan	FOXTROT-TP-2026-001, version 1.1
GitLab project	https://git-okt.sed.inf.szte.hu/softwaretesting2026/enlab/foxtrott
Related GitLab issues	https://git-okt.sed.inf.szte.hu/softwaretesting2026/enlab/foxtrott/-/issues (issue "Compile intermediate report", milestone M3)
Software Under Test

pptx2md, a Python tool that converts PowerPoint (.pptx) files to Markdown and related formats.

Item	Value
Analyzed commit	aef7428e
License	Apache License 2.0 (LICENSE file; the metadata in pyproject.toml says "MIT Licence")
Code base	10 Python files in the package pptx2md, 983 source lines (1469 lines in total)
Python	3.12.10
Team Members
Nandan Hanumanthappa Veena: Team leader, test manager (test plan, GitLab setup, manual code review, reports)
Chao Zhiyu: Test analyst, style and linting (pylint, flake8)
Wang Yujie: Test analyst, type checking and security (mypy, bandit, review of dependencies)
Xia Xiaoxue: Test analyst, complexity and maintainability (radon, duplicate-code check)

In this phase Chao Zhiyu, Wang Yujie and Xia Xiaoxue were not available. Their analysis areas were carried out by the team leader (see Deviations from the Test Plan).

Version History
Version	Release date	Description
1.0	1 November 2026	Submitted as an intermediate project deliverable
Executive Summary

This report summarises the progress of Team Foxtrot's static testing of pptx2md at commit aef7428e. No program is executed; the code is examined with five command-line tools (pylint, flake8, mypy, bandit, radon) and by manual code review.

In this phase the tools were installed in a common environment (Python 3.12.10), every tool was run once on all 10 Python files of the package, the raw outputs were saved in GitLab and one intermediate section per analysis area was written. Because Chao Zhiyu, Wang Yujie and Xia Xiaoxue were not available, the team leader carried out all of this work, including the three analysis areas assigned to them. The team leader additionally reviewed the three most problematic modules by hand and checked the tool findings against the code.

The tools reported 225 pylint findings (score 6.94/10), 110 flake8 findings, 110 mypy errors in default mode and 1 bandit finding; radon found 5 complexity hotspots and 1 duplicated block. Most findings are style, documentation or typing issues. The manual review produced 15 findings, 10 of which no tool had reported, and it confirmed the false positives among the tool results.

The most important results are two real defects. First, multi-column slides cannot be written in Markdown, Wiki or Madoko format, because types.py declares the column list as a flat list while the parser stores a list of lists. Second, the conversion of .wmf images through PIL can never run, because a local import hides the PIL Image name. The quality problems are concentrated in three modules (outputter.py, parser.py, multi_column.py), which hold 72% of the pylint findings, 103 of the 110 mypy errors and all 5 complexity hotspots.

The work deviates from the test plan in three ways: the SonarQube cross-check was replaced by a manual code review and the tool set was simplified, the intermediate deliverables were completed later than the milestone dates of the plan, and the three analysis areas of the other team members were carried out by the team leader because they were not available. These are described in the section Deviations from the Test Plan. The remaining work (mypy strict mode, classification of all findings, recommendations, individual and consolidated final reports) is planned for the final report due on 2026-12-11.

Completed Tasks

The corresponding GitLab issues are listed at https://git-okt.sed.inf.szte.hu/softwaretesting2026/enlab/foxtrott/-/issues.

Test Plan and GitLab Setup
Test plan FOXTROT-TP-2026-001 written and submitted (issue "Create test plan", milestone M1); revised to version 1.1 after the changes described below.
Original repository imported into GitLab with the method "Repository by URL"; commit aef7428e and the license recorded (issue "Clone project and set up GitLab and environment", milestone M2).
Folder structure analysis/raw/<area>/ and reports/<area>/ created and committed; milestones, labels, issue board and issues with estimates created.
Development Environment Setup
Python 3.12.10 in a virtual environment per member.
Tools installed with pip and recorded with their versions: pylint 4.1.3, flake8 7.5.0, mypy 2.4.1, bandit 1.9.4, radon 6.0.1.
Dependencies of pptx2md installed (pip install -e .) so that mypy and pylint resolve the imports.
All tools were run with default settings; the exact commands are recorded in each section and in analysis/commands.md.
Lint Analysis (TT-1)

The team leader, in place of Chao Zhiyu, ran pylint and flake8 on all Python files, saved the raw outputs, counted the findings per rule, message and file, and checked the 11 pylint errors by reading the code (issue "Lint: first analysis run").

Type Checking and Security Analysis (TT-2, TT-3)

The team leader, in place of Wang Yujie, ran mypy in default mode and bandit on all files, counted the mypy errors per category and file, and reviewed the declared dependencies and their versions in pyproject.toml (issue "Types and security: first analysis run").

Complexity and Duplication Analysis (TT-4)

The team leader, in place of Xia Xiaoxue, calculated cyclomatic complexity, maintainability index and size metrics with radon and ran the duplicate-code check of pylint (issue "Complexity: first analysis run").

Manual Code Review (TT-5)

The team leader reviewed outputter.py, parser.py and multi_column.py against the checklist of the test plan, answered the open questions left by the tool results, and compared the review with the tool findings (issue "Manual review: first pass over the code").

Intermediate Report

The intermediate sections were compiled into this report (issue "Compile intermediate report").

Achieved Results

Detailed results, including the raw outputs, are available in the project products listed at the end of this section.

Main Analysis Results
Overview by tool
Tool	Area	Total findings	Remarks
pylint 4.1.3	Lint	225 (score 6.94/10)	E 11, W 36, R 24, C 154
flake8 7.5.0	Lint	110	E501 line too long 98, E722 bare except 8, E731 2, E131 1, W291 1
mypy 2.4.1 (default mode)	Types	110 errors in 7 of 10 files	union-attr 73, arg-type 17, assignment 4, valid-type 3, import-untyped 3, list-item 2, import-not-found 2, return-value 2, attr-defined 2, var-annotated 1, operator 1
bandit 1.9.4	Security	1 (Low, high confidence)	B110 try/except/pass at parser.py:235 in 1006 lines of code
radon 6.0.1	Complexity	5 hotspots (grade C or worse) in 122 blocks	grades A 106, B 11, C 4, D 1; average complexity A (2.66)
pylint duplicate-code	Duplication	1 block	8 lines in 2 files, about 1.6% of the source lines
Manual review	All areas	15 findings	5 also found by a tool, 10 found only by the review
Findings by severity
Source	Critical	High	Medium	Low	Info
pylint	0	4	36	178	7
flake8	0	0	8	102	0
mypy (provisional, by category)	0	0	105	0	5
bandit	0	0	0	1	0
radon (hotspots, maintainability)	0	0	5	2	0

Severities in the table are provisional and follow the mapping of the individual sections (pylint E = High, W = Medium, R and C = Low; the 7 pylint errors shown to be false positives are counted as Info). After the manual review, the three pylint E0702 findings (raise of a tuple) are rated Medium instead of High, because the affected branches cannot be reached; this refinement is applied in the final report.

Findings per module
Module	pylint	mypy	Complexity hotspots	Maintainability index
multi_column.py	57	3	1	43.23
parser.py	55	17	2	33.95
outputter.py	50	83	2	20.19
types.py	23	0	0	100.00
utils.py	14	1	0	63.43
__main__.py	12	0	0	77.03
entry.py	6	4	0	100.00
log.py	4	1	0	100.00
image.py	3	1	0	100.00
__init__.py	1	0	0	100.00
Total	225	110	5	all grade A

The three modules multi_column.py, parser.py and outputter.py hold 162 of the 225 pylint findings (72%), 103 of the 110 mypy errors (94%) and all 5 hotspots. outputter.py has the lowest maintainability index (20.19, only 1.19 above the grade B boundary).

Complexity hotspots (grade C or worse)
File	Block (line)	Grade (complexity)
outputter.py	Formatter.output (33)	D (27)
multi_column.py	assign_shapes (146)	C (16)
parser.py	process_shapes (210)	C (14)
outputter.py	QuartoFormatter.output (300)	C (12)
parser.py	parse (241)	C (12)

Size of the code base (radon raw): 1469 lines (LOC), 988 logical lines, 983 source lines, 161 comment lines (11% of the lines), 308 blank lines.

Defects and Weaknesses Identified
#	Location	Description	Severity	Found by
1	types.py:159, outputter.py:43, 49	columns is declared as List[SlideElement], but the parser stores a list of lists. Formatter.output joins preface and columns and then fails with an AttributeError on a list, so multi-column slides (option --try-multi-column) break the Markdown, Wiki and Madoko output; the Quarto output works	High	Manual review
2	parser.py:173-176	The local import from wand.image import Image hides the PIL Image, so Image.open raises UnboundLocalError; the PIL conversion of .wmf images never runs and the images are normally skipped	High	pylint E0601, manual review
3	multi_column.py:166, 201, 205	raise (ValueError, "...") raises a tuple (a TypeError instead of the intended error); the branches look unreachable, so the defect is latent	Medium	pylint E0702, manual review
4	parser.py:104, 235, 250, 257, multi_column.py:74, 79, 84, utils.py:70	Eight bare except clauses that swallow every error	Medium	flake8 E722, pylint W0702, bandit B110
5	outputter.py:84-143	Base-class methods are silent no-ops; WikiFormatter and MadokoFormatter define no put_table, so tables disappear from those outputs	Medium	Manual review
6	multi_column.py:170	assign_shapes loops over slide.shapes instead of the ungrouped list, so shapes inside groups seem to be skipped (to be verified)	Medium	Manual review
7	utils.py:56, multi_column.py:210, parser.py:241	The function pptx.api.Presentation is used as a type annotation; two follow-on errors arise from it	Medium	mypy valid-type
8	entry.py:46, 48	A variable typed as WikiFormatter is assigned other formatter classes; it should have the base type Formatter	Medium	mypy assignment
9	parser.py:256	logger.warning is called with four values and no format string, so the diagnostic cannot be printed	Low	Manual review
10	parser.py:156-161	image_dir is Optional[Path] and not checked for None; the command line never passes None, only library use can	Low	mypy operator, manual review
11	outputter.py:46-72 and 310-336; multi_column.py:111-118 and parser.py:198-205	A 27-line block is duplicated inside outputter.py; an 8-line block is duplicated across two modules	Low	Manual review, pylint R0801
12	pyproject.toml vs. LICENSE	License metadata says MIT, the LICENSE file contains Apache License 2.0	Low	Dependency review
13	all modules	84 missing module, class and function docstrings	Low	pylint C0114, C0115, C0116

Further candidates for the final report are the 73 mypy union-attr errors, which are mostly false positives, the loose version bounds of the dependencies and the use of print for diagnostics in multi_column.py. The final report requires at least 10 analyzed violations; more than 10 are already identified here.

False Positives
Tool message	Count	Result
pylint E1111 (assignment from no return)	5	False positive: the base-class methods are empty and are overridden in all four subclasses
pylint E0401 and mypy import-not-found (wand.image)	2 + 2	False positive for the code: wand is a development-only dependency and not installed in the analysis environment
mypy import-untyped (tqdm, scipy.optimize)	3	Not an error of the project code: libraries without type information
mypy attr-defined (slide_width, slides)	2	False positive: follow-on errors of the wrong Presentation annotation
mypy union-attr in outputter.py	73	Mostly false positives: the code checks slide.type and element.type before each access, but mypy cannot narrow a union from a separate field; a sample check follows in the final report

Of the 11 pylint errors checked by hand, 4 are true positives and 7 are false positives (false-positive rate 64% in this sample).

Project Products
Product	Location
Test plan	GitLab wiki
Raw tool outputs	https://git-okt.sed.inf.szte.hu/softwaretesting2026/enlab/foxtrott/-/tree/main/analysis/raw
Lint section	https://git-okt.sed.inf.szte.hu/softwaretesting2026/enlab/foxtrott/-/blob/main/reports/lint/intermediate.md
Types and security section	https://git-okt.sed.inf.szte.hu/softwaretesting2026/enlab/foxtrott/-/blob/main/reports/types-security/intermediate.md
Complexity section	https://git-okt.sed.inf.szte.hu/softwaretesting2026/enlab/foxtrott/-/blob/main/reports/complexity/intermediate.md
Manual review section	https://git-okt.sed.inf.szte.hu/softwaretesting2026/enlab/foxtrott/-/blob/main/reports/manual-review/intermediate.md
Actual Effort
Task (GitLab issue)	Owner	Milestone	Planned effort	Actual effort
Create test plan	Nandan	M1	8 h	8 h
Clone project and set up GitLab and environment	Nandan	M2	4 h	4 h
Lint: first analysis run	Chao Zhiyu	M3	6 h	5 h
Types and security: first analysis run	Wang Yujie	M3	8 h	5 h
Complexity: first analysis run	Xia Xiaoxue	M3	6 h	6 h
Manual review: first pass over the code	Nandan	M3	5 h	7 h
Compile intermediate report	Nandan	M3	4 h	7 h
Total			41 h	42 h

The total actual effort is 42 h against 41 h planned (+1 h). The overruns in the manual review (+2 h) and in the report compilation (+3 h) were offset by the shorter lint (-1 h) and types and security (-3 h) work. All 42 hours were spent by the team leader, including the 16 hours of the three analysis issues that belong to the other members (5 h, 5 h and 6 h).

The actual effort is recorded on each GitLab issue with the time tracking function. The planned effort for the whole project is 75 hours. The M4 issues are planned with 34 hours; with 42 hours already spent, 33 of the 75 hours remain.

Other Resources
The team leader used a personal laptop (Windows) and the free tools listed above; no costs arose.
GitLab of the university was used for the repository, issues, milestones, board, wiki and merge requests.
An AI assistant (Claude) was used to sort and summarise tool outputs and to draft report sections. Every finding was checked against the code or the raw output by a team member, who remains responsible for the content.
Progress
Status per test type against the exit conditions of the test plan (M3)
Test type	Exit condition at the intermediate stage	Status
TT-1 Style and linting	Both tools run on all files; raw outputs committed; counts per rule and severity reported	Done
TT-2 Type checking	mypy run in default mode on all files; error counts per category reported	Done
TT-3 Basic security analysis	bandit run completely; raw output committed; counts reported; dependency list reviewed	Done
TT-4 Complexity and duplication	Cyclomatic complexity, maintainability index and size metrics calculated for all modules	Done
TT-5 Manual code review	At least 3 modules reviewed against the checklist; results documented	Done (3 modules)
Milestones
Milestone	Plan	Status
M1 Planning	Test plan submitted (2026-10-12)	Done
M2 Environment setup	Repository, GitLab structure, tools (2026-10-16)	Done; the folder structure was completed later than planned
M3 Intermediate report	First full runs and intermediate report (2026-10-29)	Done on 2026-11-01 (revised deadline)
M4 Final report	Final reports and consolidated report (2026-12-10)	Not started
Risks
PD-2 (very many findings, many of low value) occurred. The planned measures were applied: a severity scheme was agreed, the 11 pylint errors and the main mypy categories were checked by hand, and false positives were counted.
PD-4 (many mypy errors) occurred (110 errors). As planned, default mode was run first; strict mode follows in M4.
PD-5 (SonarQube cannot be run locally) was avoided by replacing SonarQube with a manual code review.
PD-3 (few findings) did not occur.
PR-2 (illness or unavailability of a team member) occurred twice: the illness of the team leader delayed the intermediate deliverables (see deviation 3), and Chao Zhiyu, Wang Yujie and Xia Xiaoxue were not available.
PR-1 (late or missing deliverables) occurred: the three analysis areas were not delivered by their owners. The plan foresees that an undelivered area is documented as not delivered and is not completed by other members. The team leader deviated from this and carried out the three areas so that all areas of the plan are covered (see deviation 5).
Remaining work (M4)
Lint: classify all findings by severity, verify the W-category findings (W0702, W0718, W1514), sample the Low findings, re-run pylint with wand installed, write recommendations.
Types and security: run mypy in strict mode, classify all errors and the bandit finding, read outputter.py and parser.py:159-160 for real defects, report the share of third-party typing errors.
Complexity: explain each of the 5 hotspots, list the 11 grade B blocks, re-run the duplicate-code check with a lower threshold, write a per-module table.
Manual review: review types.py, utils.py and __main__.py, compare the review with the final reports of the other areas.
Individual final reports, consolidated final report with prioritized recommendations, comparison of actual and planned effort (deadline 2026-12-11, 08:00).
Deviations from the Test Plan
Previous deviations
SonarQube replaced by a manual code review. The test plan version 1.0 planned a SonarQube cross-check (Docker, local server, scanner). The team replaced it by a checklist-based manual review of the code (TT-5), kept the same owner and the same effort estimates, and renamed the two corresponding GitLab issues. Reason: SonarQube needs Docker and at least 4 GB of free memory (risk PD-5), and the setup effort is not in proportion to the course task. The manual review checks the tool results independently and found 10 findings that no tool reported. The test plan was updated to version 1.1.
Simplified tool set. ruff and pip-audit were dropped, and the tools run with default settings, so the folders analysis/config/<area>/ are not used and reports/sonarqube became reports/manual-review. The dependencies are reviewed manually in pyproject.toml instead of with an automated vulnerability scan. Reason: the course exercise is better served by a small, easily reproducible tool set; the two dropped tools overlap with pylint and flake8 or need a network lookup.
Later delivery than planned. The folder structure and the first full analysis runs were finished on 2026-11-01, later than the milestone dates M2 (2026-10-16) and M3 (2026-10-29) of the plan; the intermediate report is submitted under the revised deadline. Reason: the team leader was ill and had to rest, which is risk PR-2 of the test plan (illness or unavailability of a team member). The intermediate report is submitted under the revised deadline.
Severity refinement. The pylint E0702 findings were rated High in the lint section and Medium after the manual review (unreachable branches). This is a refinement of a provisional rating, not a deviation of scope.
Three analysis areas carried out by the team leader. In the test plan the areas lint (Chao Zhiyu), types and security (Wang Yujie) and complexity (Xia Xiaoxue) are owned by these members, and the plan foresees that an area that is not delivered is documented as not delivered and is not completed by other members (PR-1). The three members were not available in this phase, so the team leader carried out the three areas himself: installing the tools, running them, saving the raw outputs and writing the intermediate sections (16 hours in total, see Actual Effort). Reason: so that the intermediate report covers all areas of the plan and the final report can build on them. The commits and merge requests of these areas are by the team leader, and the corresponding GitLab issues carry a comment with this explanation.

The Python version (3.12.10), the commit (aef7428e) and the license are as in the test plan.

Expected deviations

The scope, the tools and the final deadline (2026-12-11, 08:00) remain unchanged. Whether Chao Zhiyu, Wang Yujie and Xia Xiaoxue will be available for their M4 issues is not known yet. If they are not, the team leader will inform the instructor and either continue to carry out these tasks or document the affected areas as not delivered, as foreseen in risk PR-1 of the test plan. If the schedule for M4 is at risk, a new version of the test plan will be issued (PR-3, PR-4).

Date: 1 November 2026
