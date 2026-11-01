Intermediate section: Manual code review (TT-5)
Field	Value
Author	Nandan Hanumanthappa Veena
Analyzed commit	aef7428e
Date	2026-11-01
Test type	TT-5 Manual code review and cross-check of tool findings


1. Method

Checklist-based review (test plan 2.8.1) of the three modules with the most tool findings: outputter.py, parser.py and multi_column.py. They hold 72% of the pylint findings, 103 of the 110 mypy errors and all 5 complexity hotspots. Checklist: meaningful names; short functions doing one thing; no unused code or imports; errors handled (no bare except); no hard-coded paths or secrets; no eval, exec or unsafe subprocess; docstrings where needed. Only what is visible in the code was recorded. types.py and entry.py were not reviewed in full; targeted searches in them were used to confirm the findings that depend on them. Line numbers were counted in the files and cross-checked against the line numbers of the pylint, mypy, radon and bandit outputs.



2. Modules reviewed (summary)
Module	Names	Function size	Unused code	Error handling	Hard-coded values	Security patterns	Docs
outputter.py	OK (minor)	Issue	OK	Issue	Issue (minor)	OK	Issue
parser.py	OK (minor)	Issue	Issue (minor)	Issue	OK	OK	Issue
multi_column.py	Issue	Issue	Issue	Issue	Issue (minor)	OK	Issue


3. Checklist results per module
3.1 outputter.py
Checklist item	Result	File:line	Explanation
Meaningful names	OK (minor)	26-143	Class and method names (Formatter, put_title, get_formatted_runs) describe their job; esc_re1 and esc_re2 are not descriptive
Short functions doing one thing	Issue	33-82, 300-366	Formatter.output (50 lines, complexity 27) and QuartoFormatter.output (67 lines, complexity 12) mix iteration, list handling, title de-duplication, element dispatch, notes and slide separators
No unused code or imports	OK	15-23	All imports are used
Errors handled	Issue	30, 82, 84-143, 49-71	Base-class methods are silent no-ops (pass); WikiFormatter and MadokoFormatter define no put_table, so tables are silently dropped in those formats; the match has no default case, so unknown element types are ignored; the output file is opened in __init__ (line 30) and closed only at the end of output, so an exception leaves it open
No hard-coded paths or secrets	Issue (minor)	QuartoFormatter.put_header (from line 368)	Placeholder values (logo: img/logo.png, "Presentation Title", "Author", "Organization") are written into every generated Quarto header
No eval, exec or unsafe subprocess	OK	whole file	None used; the file only writes output and uses regular expressions
Docstrings where needed	Issue	whole file	No module, class or method docstrings
3.2 parser.py
Checklist item	Result	File:line	Explanation
Meaningful names	OK (minor)	whole file	Function names are descriptive (is_title, process_picture, ungroup_shapes); the import alias fuze_process (line 27) misspells "fuzz", and names like ph, sp, res are short
Short functions doing one thing	Issue	147-184, 210-238, 241-277	process_picture (38 lines) writes the file and converts .wmf images with nested try blocks; process_shapes (29 lines, complexity 14) handles titles, text, pictures, tables and placeholder objects; parse (37 lines, complexity 12)
No unused code or imports	Issue (minor)	15, 47, 129, 151, 187, 197-207	Imports are all used; but config and slide_idx are unused parameters in process_text_blocks and process_table; from __future__ import print_function is obsolete (the project requires Python 3.10+); global counter picture_count; ungroup_shapes is a copy of the function in multi_column.py
Errors handled	Issue	104, 235, 250, 257, 173-176, 156-161, 256	Four bare except clauses; Image is used before assignment (173); config.image_dir may be None (156-161); the logging call at line 256 passes four values to logger.warning with no format string, so logging cannot format it
No hard-coded paths or secrets	OK	whole file	Paths are built from the configuration; the cutoff 92 (line 119) is a magic number
No eval, exec or unsafe subprocess	OK	whole file	None used; image files are written under config.image_dir with a name from the input file name and the library-supplied extension
Docstrings where needed	Issue	whole file	No module or function docstrings
3.3 multi_column.py
Checklist item	Result	File:line	Explanation
Meaningful names	Issue	35, 41-54, 139, 211	f, f_gauss1/2/3, auc1/2/3; Spanish names and comments (salida = "output", pdf_modelo, "Gaussiana") mixed with English
Short functions doing one thing	Issue	64-107, 146-207	fit_column_model (44 lines) does three curve fits, the model selection and printing; assign_shapes (62 lines, complexity 16) validates, splits parameters, handles titles, scores and sorts shapes
No unused code or imports	Issue	28, 35-38, 36, 70, 73, 78, 83, 150	Function f (line 35) is never called anywhere in the package (searched all modules); commented-out code at lines 36 and 70; unused variables cov1, cov2, cov3; logger is defined but never used; shapes (line 150) is used only in the one-column branch
Errors handled	Issue	74, 79, 84, 166, 201, 205, 119	Bare except around each curve_fit; raise (ValueError, "...") raises a tuple (166, 201, 205); ungroup_shapes prints errors with print instead of logging
No hard-coded paths or secrets	Issue (minor)	94, 97, 100, 146	Magic numbers: threshold 0.86 and default slide_width_mm=1000; no paths or secrets
No eval, exec or unsafe subprocess	OK	whole file	None used
Docstrings where needed	Issue	whole file	No docstrings; the fitting algorithm (Gaussian model, threshold 0.86) is not explained anywhere



4. Findings

Severity follows the scheme of the test plan (2.8.1).

#	File:line	Finding	Severity	Also found by a tool?
1	outputter.py:43, 49; types.py:159	types.py:159 declares columns: List[SlideElement] (a flat list), but the parser stores a list of lists (slide.columns = [process_shapes(...), process_shapes(...)] in multi_column.py) and QuartoFormatter iterates the columns as lists (lines 351-353). Formatter.output follows the declared type: slide.preface + slide.columns (line 43) therefore contains lists, and element.type (line 49) fails with an AttributeError on a list. Multi-column slides crash the Markdown, Wiki and Madoko output; Quarto works. try_multi_column is off by default (types.py:78) but can be switched on with the command line option --try-multi-column (__main__.py:44, 77); neither __main__.py nor entry.py restricts it to Quarto, so the default Markdown output fails when the option is given and a multi-column slide is detected (derived by reading the code; not executed, because dynamic testing is out of scope). Pydantic models do not validate assignments by default, which is why the wrong content is accepted.	High (opt-in command line option)	Not as such: mypy has no error for the declaration or for the assignment in multi_column.py; it only reports union-attr at lines 41 and 43
2	parser.py:173-176	The local import from wand.image import Image makes Image a local name of the whole function, so Image.open(...) fails with UnboundLocalError, caught by except Exception (175). The PIL path for .wmf images can never run; wand is only a development dependency, so .wmf images are normally skipped with a warning (183-184).	High	Yes: pylint E0601
3	parser.py:156-161	config.image_dir is declared Optional[Path] (types.py:33) and process_picture does not check for None before using it at lines 156, 157, 159 and 160 (see section 5). The command line never passes None: __main__.py:68 sets image_dir=args.image_dir or args.output.parent / 'img'. The problem only occurs when ConversionConfig is built directly with image_dir=None, that is, when the package is used as a library.	Low	Yes: mypy operator (159) and list-item (160)
4	multi_column.py:166, 201, 205	raise (ValueError, "...") raises a tuple and would cause a TypeError. The branches look unreachable: num_cols comes from the parameter list length (2, 4 or 6, from fit_column_model), so the defect is latent.	Medium	Yes: pylint E0702
5	parser.py:104, 235, 250, 257; multi_column.py:74, 79, 84; utils.py:70	Eight bare except clauses that catch everything, including KeyboardInterrupt; at parser.py:235-236 and the curve_fit calls errors vanish without a trace	Medium	Yes: flake8 E722 (8), pylint W0702, bandit B110 (parser.py:235)
6	multi_column.py:170	assign_shapes loops over slide.shapes, not over the ungrouped shapes computed at line 150, so shapes inside groups seem to be skipped in two- and three-column slides (to be verified)	Medium	No
7	outputter.py:84-143	The base class defines all put_* and get_* methods as silent no-ops instead of abstract methods; WikiFormatter and MadokoFormatter define no put_table, so tables disappear from those outputs (may be a known limitation; README not checked)	Medium	No (pylint E1111 on these stubs is a false positive)
8	outputter.py:46-72 and 310-336	The 27-line match block is duplicated between Formatter.output and QuartoFormatter.output	Low	No: pylint's duplicate-code check only compares different files
9	parser.py:256	logger.warning(sp.top, sp.left, sp.width, sp.height) passes numbers as format arguments to a non-string message; the intended diagnostic cannot be printed	Low	No
10	multi_column.py:73, 75	Fallback [q2, q2 - 1] differs from the initial guess [q2, q2 - q1], while the other two fallbacks equal their guesses; looks like a typo	Low	No
11	multi_column.py:92-106, 119, 132, 152, 174	Debug output with print() in library code, while the other modules use logging	Low	No
12	all three modules	No docstrings anywhere	Low	Yes: pylint C0114, C0115, C0116
13	outputter.py (QuartoFormatter.put_header)	Placeholder values hard-coded in the generated header	Info	No
14	parser.py:15	Obsolete from __future__ import print_function	Info	No
15	multi_column.py:35	Function f is dead code: no call in any module (the fitting uses f_gauss1/2/3)	Info	No
Cross-check with the tool results
5 of the 15 findings were also reported by a tool (2, 3, 4, 5, 12); 10 were found only by the review.
The review confirmed both pylint false-positive groups: E1111 (the base-class pass stubs are overridden in all four subclasses) and E0401 (wand is a development-only dependency).
Severity change compared with the lint section: E0702 was provisionally rated High there; because the branches look unreachable, it is rated Medium here.
The overlap with the complexity hotspots is confirmed by line ranges: the raised tuples lie in assign_shapes (146-207), the bare except at parser.py:235 in process_shapes (210-238), and the mypy errors at outputter.py:39-71 and 318, 329 in the two output methods (33-82 and 300-366).


5. Answers to the open questions from the tool results

1. Union narrowing in Formatter.output (mypy union-attr, 73 errors). The element type is checked before the accesses: match element.type: (line 49) selects the case before .content and .level are used (lines 51-71), and slide.type == SlideType.General or MultiColumn (lines 40, 42) is tested before slide.elements, slide.preface and slide.columns (41, 43). mypy cannot narrow a union from a separate type field, so these union-attr errors are false positives. For the slides this is confirmed in types.py (MultiColumnSlide.type defaults to SlideType.MultiColumn, line 157); the tags of the element classes were not looked at individually. The one real problem in this area is finding 1: for MultiColumn slides, line 43 builds a list that contains lists, so the element tag check at line 49 is reached with a list.

2. parser.py around line 159 when the value is None. Line 159 is output_path = config.image_dir / f'{pic_name}.{pic_ext}'. If config.image_dir is None, this fails with a TypeError; lines 156-157 (os.path.exists, os.makedirs) and line 160 (os.path.commonpath) receive None as well. Nothing in the code checks for None. The only guard is if config.disable_image: return None at line 148. The caller process_shapes catches only AttributeError around process_picture (line 222), and parse has no handler, so a TypeError would end the whole conversion. types.py declares image_dir: Optional[Path] (line 33), so None is allowed by the type, but the command line never produces it: __main__.py:68 falls back to args.output.parent / 'img'. The TypeError can therefore only occur when the package is used as a library with image_dir=None. output_path is a plain Path (types.py:30) and cannot be None.



6. Remaining work
Review the remaining modules with tool findings: types.py, utils.py, __main__.py
Compare the review with the final reports of lint, types-security and complexity


7. Effort so far
Issue	Estimate	Actual so far
Manual review: first pass over the code	5 h	<7> h
