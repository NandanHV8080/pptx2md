# Final-stage type checking and basic security analysis (TT-2 / TT-3)

| Field | Value |
|---|---|
| ID | FOXTROT-TS-2026-002 |
| Baseline | aef7428e58b889ae608cbc12a7479a13c50e9c11 |
| Analysis repository commit | b5981add96bf62b9c8608bd392f31d3ece467a6d |
| Assigned owner | Wang Yujie |
| Actual analyst / reviewer / effort | [record actual names and hours] |
| Date | 2026-12-10 |
| Status | Technical triage prepared; human verification and merge pending |

## 1. Methods and reproducibility

Python 3.12.10, Windows, Mypy 2.4.1, Bandit 1.9.4. Commands, exit codes and environment are preserved in `analysis/raw/types-security/final/run-main.json` and `packages-main.txt`. All five runs usable. Source baseline identified by manifest; verify local git diff before merge. No converter execution or fixes. Wand 0.6.13 installed before all runs. Default and strict Mypy used `--no-incremental --show-error-codes`; filtered strict additionally disables `import-untyped` and `import-not-found`. Bandit recursively scans with JSON output; focused uses `-ll -iii` (Medium+ severity, High confidence).

## 2. Results and triage

| Run | Total | Critical | High | Medium | Low | Info |
|---|---:|---:|---:|---:|---:|---:|---:|
| mypy-default | 110 | 0 | 2 | 7 | 12 | 89 |
| mypy-strict | 284 | 0 | 2 | 10 | 183 | 89 |
| mypy-strict-filtered | 279 | 0 | 2 | 10 | 183 | 84 |
| bandit-default | 1 | 0 | 0 | 1 | 0 | 0 |
| bandit-focused | 0 | 0 | 0 | 0 | 0 | 0 |

All 674 diagnostic occurrences are classified in `final-triage.csv`; repeated runs are not unique defects. `final-triage.generated.csv` and baseline registers remain unchanged. AI-assisted group triage is not human sign-off; reviewer fields remain empty. Strict mode adds 174 occurrences (+158.2%); 168 are untyped definitions/calls (59.2% of strict total). Default reports 110 errors in seven files, strict 284 in eight, filtered 279 in eight; all check ten files. Filtering removes five import diagnostics (1.8%), retaining 98.2%. Default total matches historical 110, but two missing Wand imports become untyped imports (five total: Wand twice, tqdm twice, scipy.optimize once). Other dependency versions also differ, so historical comparison is not fully controlled. Within fresh runs, settings are the controlled variable. Bandit scans 1006 lines, no scanner errors, one B110 at parser.py:235 (Low severity, High confidence, CWE-703); focused results empty, but its aggregate metrics still record one Low finding. Project severity Medium because silent content loss is possible. No vulnerabilities or security guarantee inferred.

## 3. Detailed source analysis

| Diagnostic / location | Cause and disposition | Consequence | Correction / estimated repair effort |
|---|---|---|---|
| valid-type utils:56, multi_column:210, parser:241 | Genuine wrong annotation: pptx.Presentation factory is used as type | Inaccurate analysis and cascading attr-defined | Concrete presentation class annotation; 0.5h |
| attr-defined multi_column:216, parser:244 | Cascade from factory annotation, not missing actual attributes | Inflates raw count | Resolve root annotation then re-run; shared effort |
| arg-type entry:29 | Genuine contract mismatch: Path passed to str API; utils:51 slices it on recovery | Corrupted NULL-link recovery fails | Use pathlib operations throughout; 1–2h |
| assignment entry:44,46,48 | Type inference fixes out as WikiFormatter; three different concrete types assigned | Typing-only in ordinary valid dispatch | Annotate Formatter; 0.25h |
| operator / arg-type parser:156–159 | Genuine Optional image_dir dereference without guard | Library call may fail if None and images enabled | Validate/set default; 0.5–1h |
| list-item parser:160 | Path itself accepted by commonpath, None is not; distinguish two diagnostics | Type/environment issue versus real None problem | Use valid Path types and guard None; shared effort |
| arg-type / return-value parser:143–144,216–238 | Lists inferred narrowly despite multiple appended classes | Weak static contracts, not wrong runtime lists | Explicit List[SlideElement] / union annotations; 0.5–1h |
| assignment parser:266 | Variable inferred GeneralSlide but assigned MultiColumnSlide | Static type problem | Annotate Slide union; 0.25h |
| arg-type outputter:353 | Real flat/nested column model mismatch; Quarto assumes nested columns | Latent inconsistent model; earlier callback error can mask it | Correct column type and traversal; 2–4h |
| union-attr outputter:41,43,51–71,340–342,313–335 | Enum field is not a Literal discriminant; normal tags provide intended dispatch, but model accepts inconsistent class/tag values | Static uncertainty and potential runtime defects, not blanket false positives | Literal discriminants or isinstance; 2–4h |
| import-untyped tqdm / scipy.optimize | Missing external type information | Limits checker precision | Document or compatible stubs; 0.5–1h |
| import-untyped wand.image | Installed optional dependency lacks typing metadata | Checker precision limited; runtime native ImageMagick availability not verified | Optional extra and clear install instructions; 1h |
| B110 parser:235 | Genuine try/except/pass; catches all errors | Silent skipped content; project Medium, tool Low/High confidence | Narrow exceptions and log context; 0.5h |

### Strict-only diagnostics

- 94 `no-untyped-def` and 74 `no-untyped-call`: genuine strict-policy violations, classified Low as typing coverage weaknesses, not 168 proven runtime bugs. Annotate functions and interfaces incrementally (estimated 8–16h overall, overlapping work).
- `misc` at multi_column.py:166,201,205: tuple raises are invalid; Medium latent defects, cross-confirmed by Pylint E0702. Line 166 can be reached by an unsupported direct argument, while normal pipeline limits column counts; lines 201 and 205 are defensive branches. Replace with `raise ValueError(...)` (0.25–0.5h total).
- `log.py:21` missing StreamHandler type argument and `log.py:45` assignment of base handler to inferred subclass: Low typing weaknesses; use appropriate generic and common handler type (0.5h).
- `multi_column.py:148` missing dictionary annotation: Low; annotate shape buckets (0.25h).

The 73 union-attribute findings and eight related formatter argument warnings are classified Info as conditional inference limitations, not blanket false positives: tags are mutable/non-Literal and the actual nested-column inconsistency is classified separately. The two High findings were traced through source, not executed. The callback at parser.py:263–264 can fail before the nested data reaches a formatter, so formatter consequences are conditional on reaching that stage.

## 4. Dependencies

Historical environment from archived `installed-packages.txt`; fresh versions from `analysis/raw/types-security/final/packages-main.txt`. Python 3.12.10 historical; declared >=3.10,<4. Versions below were recorded in supplied archive, not queried live.

| Dependency | Declared constraint | Historical installed | Fresh installed |
|---|---|---|---|
| python-pptx | >=0.6.18 | 1.0.2 | 1.0.2 |
| rapidfuzz | >=0.10.0 | 3.14.6 | 3.14.7 |
| Pillow | >=6.0.0 | 13.0.0 | 13.0.0 |
| tqdm | >=4 | 4.70.1 | 4.70.1 |
| pydantic | ^2.9.2 | 2.14.2 | 2.14.4 |
| scipy | ^1.14.1 | 1.18.1 | 1.18.1 |
| numpy | ^2.1.3 | 2.5.4 | 2.5.5 |
| yapf (dev) | ^0.43.0 | Not installed | Not installed |
| isort (dev/tool transitive) | >=5.0.0 | 9.0.2 | 9.0.2 |
| pycln (dev) | ^2.4.0 | Not installed | Not installed |
| wand (dev/optional fallback) | ^0.6.13 | Not installed | 0.6.13 |

Historical isort was present as a tooling dependency, despite the intermediate section saying not installed. Loose lower bounds permit outdated versions; no CVE claims or vulnerability scanning is made. License mismatch MIT metadata versus Apache-2.0 file remains a documentation issue. Security review also notes output escaping and path/resource concerns as conditional candidates (manual MR-17/18), not proven exploits. A Bandit result alone does not establish security.


## 5. Recommendations and exit conditions

Prioritize Path recovery and nested column model/callback; narrow exception handling and validate optional image paths; correct tuple raises; introduce precise discriminants and annotate high-risk APIs before broad strict adoption. Prefer targeted stub management over blanket suppression. Use default Bandit as full record and focused as prioritization view. No dependency vulnerability audit was performed.

- [x] Five configurations executed, evidence supplied.
- [x] All 674 occurrences assigned proposed severity and disposition; two High root issues statically traced.
- [x] Dependency versions and Bandit result recorded.
- [ ] Human reviewer checks classifications, fills reviewer fields and confirms actual contributor/effort.
- [ ] Verify source unchanged, merge report and record MR link.

Actual effort: [hours] (estimated 8h). Merge request: [link or number].
