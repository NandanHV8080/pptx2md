# Final Report: Static Code Analysis of pptx2md

[[TOC]]

## 1. Document information

| Field | Value |
|---|---|
| Document identifier | FOXTROT-FR-2026-001 |
| Version / date | 1.0 / 10 December 2026 |
| Team | Foxtrot |
| Assigned report owner | Nandan Hanumanthappa Veena (team leader) |
| Approver | Dr. Beszédes Árpád (approval not yet recorded) |
| Related documents | FOXTROT-TP-2026-001; FOXTROT-IR-2026-001 |
| Software under test | pptx2md 2.0.6 |
| Source baseline | `aef7428e58b889ae608cbc12a7479a13c50e9c11` |
| Repository | [Foxtrot GitLab](https://git-okt.sed.inf.szte.hu/softwaretesting2026/enlab/foxtrott) |
| Final submission deadline | 11 December 2026, 08:00 CET |
| Status | Technical consolidation complete; actual M4 effort and named reviewer records to be confirmed from GitLab |

## 2. Executive summary

Team Foxtrot assessed the reliability, maintainability, style, type safety and basic security of pptx2md using static analysis and checklist-based source review. The converter was not executed, and the recommendations do not constitute implemented repairs. Five command-line tools were used on ten Python modules. In M4, 19 analyzer configurations were executed (seven lint, five type/security and seven complexity/duplication runs). All were recorded as usable in their execution manifests. The source baseline recorded in each manifest is unchanged.

The fresh default runs reported 228 Pylint diagnostics, 110 Flake8 diagnostics, 110 Mypy errors and one Bandit finding. Mypy strict mode reported 284 errors; Radon identified five C/D complexity hotspots among 122 analyzed blocks and Pylint reported one cross-file duplication group at both thresholds. The expanded source review documented 34 concern groups, of which 32 were source-supported and two remained contextual candidates. Five source-supported groups were rated High, 15 Medium and 12 Low; none Critical. Fourteen of the 32 had no corresponding automated diagnostic in the selected runs. These are grouped static observations, not a count of reproduced functional bugs.

The highest priorities are multi-column callback binding and nested column traversal, WMF image conversion and its ignored disabling option, and corrupted presentation recovery. The results show that filtering can reduce low-value diagnostics, strict settings can expose genuine additional violations, and code review adds coverage beyond automated rules.

## 3. Scope, objectives and methodology

The project implements TT-1 (style/lint), TT-2 (typing), TT-3 (basic security), TT-4 (complexity/duplication) and TT-5 (manual review) from the plan. The test basis includes the source package, README, pyproject.toml, LICENSE, Python style and typing guidance and the quality attributes of maintainability, reliability and security. No functional, load, usability, rendering-fidelity or dependency vulnerability tests were performed; these were excluded under the project-specific static-only scope recorded in section 2.8.7 of the plan. No test data other than source and dependency metadata was required.

Each area preserves raw outputs, exact commands, environment inventories and configuration-specific registers. Severity is assigned to project impact rather than tool message prefix alone: Critical = severe failure/security impact; High = significant likely failure under stated conditions; Medium = robustness/design issue; Low = minor maintainability/style weakness; Info = contextual or inference-related observation. Repeated occurrences across configurations are not independent bugs. AI assistance was used to organize findings and inspect source; human decisions must be recorded separately. The review was not blinded to earlier tool findings.

## 4. Environment and reproducibility

| Component | Version |
|---|---|
| Python | 3.12.10 |
| OS | Windows 10 (19045), Git Bash in VS Code |
| Pylint / Astroid | 4.1.3 / 4.4.0 |
| Flake8 | 7.5.0 |
| Mypy | 2.4.1 |
| Bandit | 1.9.4 |
| Radon | 6.0.1 |
| Wand | absent initially; 0.6.13 installed for experiment |

The shared runner `analysis/scripts/final_analysis.py` and pinned `analysis/requirements.txt` were integrated before final execution. Run from repository root in the prepared environment:

```bash
python analysis/scripts/final_analysis.py run lint
# After recording the Wand-absent run:
python -m pip install "wand==0.6.13"
python analysis/scripts/final_analysis.py run lint --variant wand
python analysis/scripts/final_analysis.py run types-security
python analysis/scripts/final_analysis.py run complexity
```

The commands are reproduced here for traceability, not as instructions to overwrite completed evidence. See per-area `run-main.json`, and lint `run-wand.json`, for exact analyzer arguments. The repository commits at execution were `a6061e5` (lint), `b5981ad` (types/security), and `f02a906` (complexity); the source baseline remained the same in all manifests. A final Git comparison should be recorded separately. Nonzero diagnostic exit codes are expected; they are not necessarily execution errors.

## 5. Final results and configuration experiments

| Tool/configuration | Intermediate reference | Final result | Interpretation |
|---|---:|---:|---|
| Pylint default | 225 | 228 | Three additional E1307 inference diagnostics |
| Pylint 120 characters | — | 189 | 39 fewer (17.1%) |
| Pylint E/W/F | — | 50 | 178 fewer (78.1%); design/style rules excluded |
| Pylint after Wand | — | 226 | Two import errors removed |
| Flake8 default | 110 | 110 | Reproduced |
| Flake8 120 characters | — | 12 | 98 fewer (89.1%) |
| Flake8 focused E722/E731/E9/F | — | 10 | 100 fewer (90.9%) |
| Mypy default | 110 | 110 | Same total, changed import diagnostic composition |
| Mypy strict | — | 284 | 174 additional (158.2%) |
| Mypy strict filtered imports | — | 279 | Five fewer; 98.2% retained |
| Bandit default | 1 | 1 | B110, Low severity / High confidence |
| Bandit medium+ / high confidence | — | 0 | Existing finding excluded, not repaired |
| Radon full / B+ / C+ | 122 / — / 5 | 122 / 16 / 5 | B+ reduces scope 86.9%; C+ 95.9% |
| Pylint duplicate threshold 4 / 3 | 1 / — | 1 / 1 | Same group at both thresholds |

### 5.1 Lint (TT-1)

YAPF and isort already specify 120 characters in pyproject.toml. Aligning the analyzers with that convention eliminates 39 C0301 and 98 E501 diagnostics without changing source. Focused Flake8 retains eight E722 bare exceptions and two E731 lambda assignments. Full Pylint preserves design/resource checks that focused mode drops. Scores: historical 6.94, fresh default 6.77, 120-character 7.22, focused 8.80 and Wand 6.89 out of 10. Scores across different rule sets do not measure equivalent source quality. The reason for the additional E1307 reports compared with the historical run is not established by counts alone.

The default Pylint error sample contains 14 occurrences: four genuine violations (one E0601, three E0702), five E1111 false positives in normal concrete formatter usage, three likely E1307 NumPy inference false positives, and two E0401 environment-dependent imports. The combined false-positive/likely proportion is 8/14 (57.1%), not an estimate of all lint diagnostics. Installing Wand removes both E0401 messages but does not establish native ImageMagick availability or successful WMF conversion. The original 11-error sample can be refined to five false positives and two environment-dependent observations rather than conflating both.

### 5.2 Types and security (TT-2/TT-3)

Strict mode adds 94 no-untyped-def, 74 no-untyped-call, three misc (invalid tuple raises), one assignment, one type-arg and one var-annotated diagnostic. The 168 untyped definitions/calls account for 59.2% of strict output and primarily reflect annotation coverage. The 73 union-attr diagnostics per run and related argument errors are conditional inference limitations: ordinary enum tags do not enforce class invariants. The factory-as-type annotation produces cascading attr-defined errors. The two High root concerns are the Path recovery mismatch and nested multi-column structure. Strict Mypy independently corroborates the three Pylint E0702 findings.

Wand installation changes the two import-not-found diagnostics into import-untyped; the total import diagnostics remains five. Filtering only these codes removes five strict findings. Bandit B110 at parser.py:235 is a genuine silent exception pattern, rated Medium for project robustness while retaining the tool's Low severity and High confidence. The focused scan reports zero because of its thresholds, not because the program is proven secure. No dependency vulnerability audit or exploit testing was performed.

### 5.3 Revised severity register totals

The following totals are derived from the supplied working CSV registers (AI-assisted assessments, not independently verified human acceptance counts).

| Configuration | Total | Critical | High | Medium | Low | Info |
|---|---:|---:|---:|---:|---:|---:|
| pylint-default | 228 | 0 | 1 | 22 | 193 | 12 |
| pylint-120 | 189 | 0 | 1 | 22 | 154 | 12 |
| pylint-focused | 50 | 0 | 1 | 20 | 18 | 11 |
| flake8-default | 110 | 0 | 0 | 8 | 102 | 0 |
| flake8-120 | 12 | 0 | 0 | 8 | 4 | 0 |
| flake8-focused | 10 | 0 | 0 | 8 | 2 | 0 |
| pylint-wand | 226 | 0 | 1 | 22 | 193 | 10 |
| mypy-default | 110 | 0 | 2 | 7 | 12 | 89 |
| mypy-strict | 284 | 0 | 2 | 10 | 183 | 89 |
| mypy-strict-filtered | 279 | 0 | 2 | 10 | 183 | 84 |
| bandit-default | 1 | 0 | 0 | 1 | 0 | 0 |
| bandit-focused | 0 | 0 | 0 | 0 | 0 | 0 |
| duplicates-4 | 1 | 0 | 0 | 0 | 1 | 0 |
| duplicates-3 | 1 | 0 | 0 | 0 | 1 | 0 |

The lint ledger contains 825 occurrences, types/security 674 and duplication two; 1,501 diagnostic occurrences across repeated configurations. Radon metrics and manual groups are separate; no grand total of unique bugs can be inferred.

### 5.4 Dependency review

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

RapidFuzz, Pydantic and NumPy versions changed between phases; this limits causal interpretation of historical versus fresh diagnostics. Wand is optional at runtime but declared as a development dependency. Loose dependency bounds and the MIT metadata versus Apache-2.0 license file are documented concerns, not vulnerability findings.

## 6. Complexity and maintainability (TT-4)

| Module | LOC | SLOC | MI | Grade |
|---|---:|---:|---:|---|
| __init__.py | 18 | 3 | 100.00 | A |
| __main__.py | 93 | 67 | 77.03 | A |
| entry.py | 51 | 27 | 100.00 | A |
| image.py | 37 | 5 | 100.00 | A |
| log.py | 51 | 27 | 100.00 | A |
| multi_column.py | 245 | 167 | 43.23 | A |
| outputter.py | 423 | 308 | 20.19 | A |
| parser.py | 277 | 218 | 33.95 | A |
| types.py | 173 | 84 | 100.00 | A |
| utils.py | 101 | 77 | 63.43 | A |
| Total | 1469 | 983 | — | — |

Total LLOC 988; comments 161 (11.0% of LOC); blank lines 308. Average cyclomatic complexity 2.66 (A). Distribution: A 106 (86.9%), B 11, C 4, D 1, E/F 0. All module MI grades are A, but outputter.py is only 1.19 above the B boundary. All metrics reproduce the intermediate results.

| Hotspot | CC / grade | Severity | Recommendation / approximate repair effort |
|---|---|---|---|
| outputter.py:33 Formatter.output | 27/D | Medium | Separate element dispatch and traversal; 3–5h |
| multi_column.py:146 assign_shapes | 16/C | Medium | Separate validation and column assignment; 2–4h |
| parser.py:210 process_shapes | 14/C | Medium | Split shape classification and exception handling; 2–3h |
| outputter.py:300 QuartoFormatter.output | 12/C | Medium | Share formatter logic; isolate columns; 3–5h |
| parser.py:241 parse | 12/C | Medium | Split slide processing and fallback; 2–3h |

Both Pylint duplication thresholds identify the same eight-line group in multi_column.py:111–118 and parser.py:198–205 (Low); extract shared shape ungrouping and consistent logging (1–2h). Manual inspection identifies repeated dispatch at outputter.py:46–72/310–336 and repeated Markdown/Quarto helpers around 165–201/387–423 (Low). The threshold experiment demonstrates no additional yield on this baseline, not absence of duplication. The hotspot register covers all five C/D blocks, eleven B blocks, one MI concern and two within-file duplication concerns.

## 7. Checklist-based source review (TT-5)

All ten modules and supporting files were inspected with LLM assistance, not just tool-flagged lines. Criteria were defined explicitly; the original reports were available, so the review is not blinded. Findings were compared with raw final diagnostics and categorized as direct, partial or no matching automated overlap. This measures overlap within the selected review population, not tool sensitivity on all possible defects.

| ID | Criterion and question |
|---|---|
| RC-01 | Names/readability: are identifiers understandable and consistent? |
| RC-02 | Formatting: indentation, spacing, trailing whitespace, 120-character project policy? |
| RC-03 | Documentation: are non-obvious contracts and algorithms explained accurately? |
| RC-04 | Structure: does each function have a focused responsibility? |
| RC-05 | Types/data model: are annotations, values, unions and invariants consistent across callers? |
| RC-06 | Boundary conditions: are empty, invalid, optional and out-of-range values handled? |
| RC-07 | Exceptions: are expected exceptions caught narrowly, unexpected errors visible? |
| RC-08 | Resources: are files, directories, paths, and cleanup safe on error? |
| RC-09 | Security: are untrusted data and output contexts handled safely; no secrets/eval/exec/unsafe shell? |
| RC-10 | Duplication: do repeated implementations risk inconsistent behavior? |
| RC-11 | Dead code: unused functions, imports, variables or commented code? |
| RC-12 | Configuration: do flags and defaults have the advertised effect? |
| RC-13 | Dependencies/portability: optional packages, encoding, OS paths? |
| RC-14 | Logic: do branches, ordering, state and call signatures agree? |
| RC-15 | Diagnostics: useful messages, logging versus print, no silent data loss? |
| RC-16 | Documentation/metadata: consistency between README, API, package metadata and license? |

### 7.1 Coverage and observations

All ten package files were inspected in the supplied archive by the LLM assistant. The source inspection followed the checklist and included paths with no automated findings; earlier reports were available, so this is not a blinded review. Record the human reviewer and verification date before submission. A dash means not applicable or no further issue identified, not proof of correctness. Findings are linked by ID. Positive observations are included, rather than assuming every file is defective.

| Module (lines) | Main responsibility | Positive observation | Findings / criteria |
|---|---|---|---|
| __init__.py (1–18) | Public API exports | Explicit __all__, narrow public API | RC-03 missing module docstring; no substantive issue identified |
| __main__.py (1–93) | CLI/config | Uses Path, provides defaults | MR-07, MR-13, MR-19, MR-24; RC-02/06/12/14/16 |
| entry.py (1–51) | Conversion orchestration | Explicit format dispatch | MR-08, MR-13, MR-17, MR-20; RC-05/08/12/13 |
| image.py (1–37) | WMF helper | Lazy optional import | MR-16, MR-21; RC-03/11/13 |
| log.py (1–51) | Progress-compatible logging | emit calls handleError when formatting fails | MR-22, MR-33; RC-07/14/15 |
| multi_column.py (1–245) | Layout detection and partitioning | Dedicated Gaussian helpers | MR-01, MR-02, MR-05, MR-06, MR-10, MR-14, MR-15, MR-23; RC-01/03/04/05/06/07/10/11/14/15 |
| outputter.py (1–423) | Markdown/Wiki/Madoko/Quarto writers | UTF-8 output, format-specific subclasses | MR-02, MR-04, MR-11, MR-12, MR-18, MR-25, MR-26; RC-04/05/08/09/10/14/16 |
| parser.py (1–277) | PPTX to model | Shared text-run parsing, skip notes option | MR-01, MR-03, MR-05, MR-07, MR-09, MR-10, MR-14, MR-15, MR-17, MR-23, MR-31, MR-32, MR-34; RC-04/05/06/07/08/11/12/14/15 |
| types.py (1–173) | Configuration and data models | Explicit named model classes and enum tags | MR-02, MR-09, MR-12, MR-13, MR-19; RC-05/06/12/16 |
| utils.py (1–101) | Load/repair PPTX, custom titles, color | Explicit UTF-8 title reader, file existence check | MR-08, MR-05, MR-17, MR-27; RC-05/06/07/08/13/14 |
| README/pyproject/LICENSE | Public contract/dependencies | Explicit runtime dependencies and Apache license file | MR-07, MR-13, MR-16, MR-28; RC-12/13/16 |


| Detection category | All groups | Source-supported groups |
|---|---:|---:|
| Direct automated overlap | 12 | 12 |
| Partial automated overlap | 6 | 6 |
| Manual only | 16 | 14 |
| Total | 34 | 32 |

The source-supported manual-only share is 14/32 (43.75%). Two contextual candidates (MR-18 and MR-23) are excluded from the supported subtotal. No runtime failure or exploit was reproduced. The five High groups are related in places but describe separate mechanisms.

## 8. Detailed finding analysis and prioritized recommendations

The following register consolidates the manual review and cross-tool evidence, retaining IDs for traceability. It provides source locations, causes, expected consequences, severity, recommended corrections and approximate developer repair effort. The estimates overlap and are not project testing hours. All suggested changes remain recommendations.

Static findings are source-supported defects, weaknesses or observations, not observed runtime failures. Candidates require additional context. Direct means a tool reports the relevant violation; partial means a tool reports a symptom or narrower component; manual only means no direct or partial diagnostic of this specific concern was identified in the final outputs. Related complexity metrics alone do not count as detection. A group can contain several locations and some groups are related; counts are not unique bug totals.

| ID | Severity | Source assessment | Location / criterion | Cause and expected consequence | Proposed correction / estimated repair effort | Automated overlap | Final tool evidence |
| --- | --- | --- | --- | --- | --- | --- | --- |
| MR-01 | High | Static | parser.py:210,263–265; multi_column.py:233,236–243; RC-05/14 | partial binds config and slide_id by keyword, but process_shapes(config,current_shapes,slide_id) is called with shape list as first positional argument. If multiple columns detected, Python binds config twice and raises TypeError before formatting. This also affects Quarto. | Bind first parameter positionally or use explicit current_shapes keyword; specify callable type; 0.5–1h | Manual only | No direct callback-binding diagnostic; no-untyped-call is not detection of this defect. |
| MR-02 | High | Static (masked by MR-01) | types.py:156–160; multi_column.py:229–243; outputter.py:39–49,351–353; RC-05/14 | columns declared list of elements but assigned nested lists after model construction. Base formatter concatenates nested lists into elements, then reads .type on list; Quarto expects nested lists. | Correct nested annotation, enforce invariants and flatten for non-column output; 2–4h | Direct | mypy-strict-220 (arg-type outputter:353); model/formatter failure traced manually. |
| MR-03 | High | Static | parser.py:23,173–176; RC-07/13/14 | Local Wand Image import makes PIL Image reference local before assignment. PIL path cannot succeed. Fallback requires optional Wand/backend. | Alias PILImage and WandImage; handle supported formats explicitly; 0.5–1h | Direct | pylint-default-161 E0601; W0621/W0404/W0611 at parser:176/23. |
| MR-04 | Medium | Static behavior | outputter.py:123–143,204–290; RC-04/16 | Wiki/Madoko do not override put_table; base method silently passes. Tables are lost in these formats; README advertises table support generally. | Implement format-specific output or clearly document unsupported feature and warn; 2–4h | Manual only | E1111 refers to different base methods; no missing-table implementation diagnostic. |
| MR-05 | Medium | Static | parser.py:104,235,250,257; multi_column.py:74,79,84; utils.py:70; RC-07/15 | Eight bare except clauses catch interruption/system-exit as well as normal exceptions; several silently skip content or fitting errors. | Narrow exception types, log reason/context; 2–3h | Direct | Flake8 E722 (8), Pylint W0702 (7), bandit-default-001 B110 parser:235. |
| MR-06 | Medium | Static, latent | multi_column.py:166,201,205; RC-07/14 | raise (ValueError, message) raises tuple, not exception. Internal normal parameter lengths restrict branches; direct invalid call can trigger 166. | raise ValueError(message); 0.25h | Direct | Pylint E0702 (3); mypy-strict-037/041/042 misc; filtered strict also retains all three. |
| MR-07 | High | Static | README:85,157; __main__.py:35–37,72; types.py:45; parser.py:147–184; RC-12/16 | disable_wmf is accepted and documented but never checked by conversion code. WMF conversion attempted despite disable flag; if fallback fails image may be omitted. | Check flag before conversion and return original WMF path; clarify behavior; 0.5–1h | Manual only | No rule identifies unused configuration flag across API/CLI/parser. |
| MR-08 | High | Static conditional | entry.py:29; utils.py:28–53,56–73; RC-05/08/14 | Config provides Path but load_pptx annotates str; recovery slices file_path[:-5], which fails for Path after corrupt NULL relationship detection. Bare handler raises original KeyError. | Accept Path, use Path.with_name/stem, preserve original cause; 1–2h | Partial | mypy-strict-278 arg-type entry:29 detects Path/str mismatch, not failure in recovery slice. |
| MR-09 | Medium | Static | types.py:33,42; parser.py:148–161; RC-05/06 | image_dir permits None yet exists/makedirs/path join use it without guard. CLI assigns a default; direct library call with None can fail. | Require valid image directory when enabled or set fallback; 0.5–1h | Direct | mypy-strict-259/260/261/263 (arg-type/operator/list-item); Path itself at 262 is a separate typing limitation. |
| MR-10 | Medium | Static conditional | multi_column.py:150,170–190; RC-10/14 | Computes flattened/sorted shapes then iterates raw slide.shapes for 2/3 columns, so grouped children and tables (not picture/text-frame) are omitted by the assignment condition. | Reuse flattened list and explicitly handle tables/group positioning; 2–3h | Manual only | Radon assign_shapes C16 measures complexity, not omitted group/table shapes. |
| MR-11 | Low | Static | outputter.py:46–72,310–336; 164–201,384–423; RC-10 | Repeated element dispatch plus near-identical Markdown/Quarto methods. Changes can diverge. | Extract shared element renderer and formatter helpers; 3–5h | Manual only | Complexity report DUP-02/DUP-03 are manual observations, not R0801 results. |
| MR-12 | Medium | Static invariant weakness | types.py:118–145,156–169; outputter.py:40–71,313–353; RC-05 | Tags are ordinary Enum fields with defaults, not enforced Literal discriminants. Mypy cannot narrow reliably; mismatched tag/class can bypass expected guard. | Use Literal tags and discriminated union or isinstance dispatch; annotate nested columns; 2–4h | Partial | 73 union-attr plus 8 related formatter arg-type diagnostics per Mypy run; invariant weakness requires manual reasoning. |
| MR-13 | Medium | Static | __main__.py:45–47,62; entry.py:41–48; types.py:60–67; README:161–164; RC-12/16 | CLI flags not mutually exclusive; wiki > mdk > qmd dispatch differs from extension selection (wiki > qmd > md); library README lists wiki/mdk/qmd rather than is_wiki/is_mdk/is_qmd. | Mutually exclusive argparse group and model validation; document true field names; 1–2h | Manual only | No rule compares CLI extension priority, dispatch and README API fields. |
| MR-14 | Low | Static | parser.py:195–208; multi_column.py:110–120; RC-05/10/15 | Same recursive shape ungrouping implemented twice, with different diagnostic methods; parser return type incorrectly promises slide elements, actually raw shapes. The incorrect return annotation is a separate related typing concern. | Shared typed shape utility, consistent logging; 1–2h | Direct | duplicates-4-001 and duplicates-3-001 R0801; raw matched ranges multi_column:111–118, parser:198–205. |
| MR-15 | Low | Static | parser.py:256; multi_column.py:92–106,119,132,152,174; RC-15 | logger.warning receives numeric message plus args without placeholders; logging formatting can fail. Debug print calls bypass configured logger. | Use logger.warning("top=%s left=%s width=%s height=%s", ...), replace print with debug logging; 0.5–1h | Manual only | E1307 at multi_column:92 is NumPy inference, not parser:256 logging call; W1203 concerns eager interpolation, not this issue. |
| MR-16 | Medium | Static context | image.py:33; parser.py:176; pyproject.toml; RC-13/16 | Wand is declared development-only but used at runtime as optional conversion fallback. README does mention manual installation. Missing package is environmental, not an unconditional code error. | Document optional extra and native ImageMagick requirement; retain graceful fallback; 1h | Direct | Pylint E0401 x2 removed with Wand; Mypy import-untyped at both Wand imports; packaging concern reviewed manually. |
| MR-17 | Medium | Static | entry.py:35–37; utils.py:28–53; outputter.py:28–31,82,366; RC-08/13 | JSON output does not create parent dirs and uses platform encoding; repair temp dir and opened files not protected by finally/context managers; output writers close only on normal completion. | Create parent, UTF-8, context managers and TemporaryDirectory; 2–3h | Partial | Pylint W1514 entry:36/utils:39; R1732 outputter:30/utils:39. Missing parent/cleanup paths traced manually. |
| MR-18 | Medium | Candidate — human/context validation needed | outputter.py:173,178–181,221–223,264–269,282,397,400; RC-09/16 | Table cell pipe characters not escaped; raw HTML src and hyperlink URLs interpolated into output. Untrusted inputs may break Markdown or emit unsafe links/HTML depending on consumer. No exploit demonstrated. | Escape for target syntax; validate URL schemes when required; document trust model; 2–4h | Manual only | Bandit B110 does not assess output escaping or hyperlink safety. |
| MR-19 | Medium | Static lack of validation; impact conditional | __main__.py:33,48–52; types.py:39,69,72; parser.py:244–246; RC-06 | No positive/range validation for page or image width; page 0 or beyond end results in no slide output, without diagnostic. Negative minimum block size accepts nearly everything. | Enforce allowed ranges and report invalid page; 1–2h | Manual only | No range-validation diagnostic for page, width or min_block_size. |
| MR-20 | Medium | Static type issue | entry.py:41–48; RC-05 | Variable out inferred WikiFormatter and assigned three other types; common interface exists. Runtime dispatch itself valid for one flag. | Annotate out: outputter.Formatter; 0.25h | Direct | mypy-strict-279/280/281 assignment at entry:44/46/48. |
| MR-21 | Low | Static | image.py:24–31; multi_column.py:35–38,70,73–85; parser.py:15; RC-01/03/11 | Commented code, unused fit helper, unused covariance variables and obsolete Python 2 future import. | Remove obsolete code after confirming external use; use descriptive names; 0.5–1h | Partial | Pylint W0612 multi_column:73/78/83; commented/unused helper and obsolete future import identified by source reading. |
| MR-22 | Low | Static behavior | __main__.py:23; log.py:32–51; RC-14/15 | Importing CLI module sets global logging and removes root handlers; potentially intrusive when imported rather than run. emit's broad catch is intentional. | Initialize logging inside main; preserve or document handlers; 0.5–1h | Manual only | W0718 at log:28 is unrelated to import-time root logger mutation. |
| MR-23 | Medium | Candidate — human/context validation needed | multi_column.py:31–32,73–75,94–106,138–139,182–189,216–222; RC-03/06/14 | Slide width is wrapped in Length without .mm while centroids and sigma use .mm; array extent uses EMU magnitude. Also q2-1 fallback differs from q2-q1, and empty input or nonpositive sigma lacks guard. Unit inconsistency is source-supported; magnitude/performance and model-selection impact not measured. | Verify model intent/units, use .mm, positive sigma, handle empty inputs and document thresholds; 2–4h | Manual only | Radon C hotspot is a prioritization signal, not a unit or numerical correctness diagnosis. |
| MR-24 | Low | Static | __main__.py:33,43; types.py:58; outputter.py:372; parser.py:81; RC-01/02/03 | “maximum image with” typo, “deliniate” typo, trailing whitespace in Quarto YAML; inconsistent single/double quote conventions. Hanging indentation at parser:81 also fails Flake8 E131. | Correct help/docstrings, strip trailing whitespace; 0.25–0.5h | Partial | flake8-default-065 W291 outputter:372; flake8-default-075 E131 parser:81 (additional formatting); typos manual. |
| MR-25 | Low | Static | outputter.py:368–382; types.py:139–140; outputter.py:69,333; RC-03/16 | Quarto header hard-codes author/logo/organization; image model alt_text is not propagated to output. May be intended template but should be explicit. | Document template or expose config, pass meaningful alt text; 1–2h | Manual only | No tool reports hard-coded Quarto metadata or unused alt-text field as an output contract issue. |
| MR-26 | Medium | Static behavior | parser.py:98–109; outputter.py:111–114; README:194–197; RC-14/16 | Text can have both accent and strong flags; elif in formatter applies only accent, losing bold when both set. | Define intended precedence or nest both styles; 0.5–1h | Manual only | No diagnostic for mutually exclusive emphasis branches. |
| MR-27 | Medium | Static conditional | utils.py:80–95; RC-06/14 | while line[cnt] == ' ' lacks bounds guard; a final line of spaces without newline can cause IndexError; empty/whitespace lines also become empty-title entries. | Strip newline, skip empty lines, use bounded indentation calculation; 0.5–1h | Manual only | No diagnostic for indexing an all-space final line. |
| MR-28 | Low | Static | pyproject.toml:7, LICENSE; RC-16 | Package metadata says MIT Licence, LICENSE and headers say Apache 2.0. | Ask maintainers to reconcile license metadata; 0.25h | Manual only | Dependency report also observes license mismatch manually; not an automated diagnostic. |
| MR-29 | Low | Static | outputter.py:33–82; parser.py:210–277; multi_column.py:146–207; RC-03/04 | Long complex functions lack explanatory docstrings. Baseline shows 84 missing docstrings and 5 C+ blocks. | Explain contracts and decompose responsibilities; 3–5h | Direct | 84 Pylint C0114/C0115/C0116; Radon C+ five blocks; complexity report hotspot ledger. |
| MR-30 | Medium | Static typing issue | utils.py:56; parser.py:24,241; multi_column.py:21,210; RC-05 | Imported Presentation is factory function, not type; two follow-on attribute diagnostics. | Import concrete pptx.presentation.Presentation for typing and alias factory; 0.5h | Direct | mypy-strict-009/044/274 valid-type, 046/275 attr-defined cascade. |
| MR-31 | Low | Static state weakness | parser.py:44,151–164; entry.py:25–33; RC-08/14 | Global picture_count persists across convert calls in the same process, making output names depend on earlier conversions; concurrent usage may be inconsistent. | Use conversion-local counter or explicit context; 1–2h | Partial | pylint-default-158 W0603 identifies global statement, not cross-conversion state persistence. |
| MR-32 | Medium | Static conditional | parser.py:159–161; RC-06/08/13/14 | Image paths are relative to the common ancestor of output file and image directory rather than the output parent. For output in subfolder A and images in sibling B, the generated path B/file resolves incorrectly from A. On Windows different drives can raise ValueError in commonpath. | Compute relative path from config.output_path.parent; handle incompatible drives and output format path syntax; 1–2h | Manual only | Mypy list-item concerns typing, not relative path base or cross-drive failure. |
| MR-33 | Low | Static typing weakness | log.py:43–45; RC-05 | Handler variable inferred as TqdmStreamHandler, then assigned standard StreamHandler; runtime interface is compatible. | Annotate stream_handler as logging.StreamHandler or Handler; 0.25h | Direct | mypy-strict-007 assignment log:45; missing common base annotation. |
| MR-34 | Low | Static typing weakness | parser.py:129–144,210–238,260–268; RC-05 | Lists inferred from first appended subtype, then receive other element subtypes; result_slide inferred as GeneralSlide then receives MultiColumnSlide. Runtime list operations are valid, but static contracts are not explicit. | Annotate lists with declared union element types and result_slide with Slide; 0.5–1h | Direct | mypy-strict-256/257/269–273/276; list inference and slide union assignment. |

### 8.1 Recommended implementation order

1. High: fix callback argument binding and nested column contract/traversal (MR-01/02); fix PIL/Wand shadowing and honor disable-wmf (MR-03/07); repair Path handling (MR-08). The callback can mask the downstream column failure; Quarto is not proven functional.
2. Medium: narrow exception handlers and fix tuple raises; handle missing tables/grouped shapes and optional paths; validate CLI flags and boundaries; correct relative image paths; strengthen model discriminants and resource cleanup. Investigate MR-18 and MR-23 before treating them as established defects.
3. Low: extract shared helpers, standardize diagnostics, add precise annotations and docstrings, remove obsolete code, clarify formatting/template behavior and reconcile license metadata.
4. Future work outside this project: add targeted regression tests for the above failure paths, check dependency advisories and evaluate output fidelity/security under representative inputs.

## 9. Project products and exit criteria

| Area | Deliverable | Technical status |
|---|---|---|
| TT-1 | [Lint report](https://git-okt.sed.inf.szte.hu/softwaretesting2026/enlab/foxtrott/-/blob/main/reports/lint/final.md), final-triage.csv | Executed, classified, reported |
| TT-2/TT-3 | [Types/security report](https://git-okt.sed.inf.szte.hu/softwaretesting2026/enlab/foxtrott/-/blob/main/reports/types-security/final.md), final-triage.csv | Executed including strict, classified, dependency review recorded |
| TT-4 | [Complexity report](https://git-okt.sed.inf.szte.hu/softwaretesting2026/enlab/foxtrott/-/blob/main/reports/complexity/final.md), final-triage.csv, hotspot-triage.csv | Metrics and duplicates explained |
| TT-5 | [Manual review](https://git-okt.sed.inf.szte.hu/softwaretesting2026/enlab/foxtrott/-/blob/main/reports/manual-review/final.md), review-findings.csv, review-checklist.csv | Source review and comparison prepared |
| Consolidation | reports/final-report.md and GitLab Wiki | Technical consolidation prepared |

Raw outputs: `analysis/raw/lint/final/`, `analysis/raw/types-security/final/`, `analysis/raw/complexity/final/`. Configuration experiments: `analysis/config/`. The technical outputs satisfy the analysis portion of the exit criteria in plan section 2.8.3. The team leader reports completing the preceding integration steps; Types/security merge `f02a906` is corroborated by terminal evidence, and later analysis starts from that commit. Exact other MR IDs, named human review decisions and final GitLab issue/time records have not been supplied in the archived evidence. Verify them before claiming full administrative closure. The consolidated report merge and Wiki submission are separate final steps.

## 10. Estimated versus actual effort

| Issue | Assigned owner | Planned (h) | Actual (h) | Variance (h) |
|---|---|---:|---:|---:|
| Create test plan | Nandan | 8 | 8 | 0 |
| Clone/setup | Nandan | 4 | 4 | 0 |
| Lint first run | Chao Zhiyu | 6 | 5 | -1 |
| Types/security first run | Wang Yujie | 8 | 5 | -3 |
| Complexity first run | Xia Xiaoxue | 6 | 6 | 0 |
| Manual review first pass | Nandan | 5 | 7 | +2 |
| Intermediate report | Nandan | 4 | 7 | +3 |
| M1–M3 subtotal | | 41 | 42 | +1 |
| Lint final | Chao Zhiyu | 6 | Not recorded in supplied evidence | — |
| Types/security final | Wang Yujie | 8 | Not recorded in supplied evidence | — |
| Complexity final | Xia Xiaoxue | 6 | Not recorded in supplied evidence | — |
| Manual final cross-check | Nandan | 4 | Not recorded in supplied evidence | — |
| Consolidated final report | Nandan | 10 | Not recorded in supplied evidence | — |
| M4 subtotal | | 34 | Pending actual records | — |
| Project total | | 75 | 42 + actual M4 hours | Actual total − 75 |

The intermediate report records all 42 hours as performed by the team leader, including 16 hours assigned to other members. The M4 assigned owners above come from the plan, not an assertion of actual participation. Enter actual contributor(s), reviewer(s), time and variance from the GitLab records before final submission. Historical effort was 2.4% over plan (1/41); no final total or overall variance can be established without M4 actuals. The 34-hour M4 allocation is a plan, not actual effort.

## 11. Deviations and limitations

- The project-specific instructor recommendation recorded in the test plan limits work to static testing. No dynamic activity was added.
- The intermediate report records replacement of the SonarQube cross-check by manual review, simplified tools, delayed intermediate deliverables and team-leader substitution for unavailable members. The original uploaded plan and intermediate report reference different plan versions (1.0 and 1.1 respectively); this report retains the documented deviations rather than asserting an unseen revised plan was inspected.
- The instructor's M4 feedback led to broader configurations and expanded review of all ten modules and supporting files, beyond the initial three high-finding modules.
- Dependency versions changed between phases. Comparisons among fresh configurations are more controlled than comparisons with historical diagnostics; Wand was deliberately changed in the import experiment.
- Static analysis cannot establish functional correctness, performance, exploitability or absence of defects. Rule-level triage and AI-assisted source assessment are not substitutes for named human verification. Contextual candidates remain explicitly labeled.
- No repairs were implemented. Configuration filtering changes what is reported, not source quality. The effort and reviewer fields in the supplied report snapshot were incomplete; subsequent closure is user-reported, not independently audited.

## 12. Instructor feedback and lessons learned

| Feedback | Response / evidence |
|---|---|
| Experiment with tool configurations and filtering | 19 usable runs, 120-character lint alignment, focused profiles, Wand experiment, strict/filtered Mypy, Bandit thresholds, Radon grade filters and duplication thresholds |
| Review code itself, not only tool findings | 16 review criteria, all 10 modules plus metadata/docs, 34 groups including formatting and logic, 14 supported manual-only groups |

Lessons: preserve full outputs before filtering; select thresholds according to risk; separate environment diagnostics and inference limitations from genuine violations; treat metrics as prioritization signals, not bugs; use strict typing on high-risk interfaces; cross-check independent tools and code contracts; track actual contributions and effort continuously. The unchanged duplicate group illustrates that a configuration change may have no additional yield and still be informative.

## 13. Conclusion

The technical static analysis objectives were achieved: all five tools were used, alternative configurations evaluated, diagnostics classified, complexity hotspots explained, and checklist-based review expanded and compared with automated results. The findings indicate that maintainability is generally acceptable by aggregate metrics but important reliability risks remain in multi-column conversion, image handling and recovery. Prioritize the five High groups and targeted robustness improvements before broader style refactoring. The analysis does not certify the converter as correct or secure. Full project closure requires the actual time records, human sign-off, all issue closures, consolidated merge and Wiki submission by the deadline.

## 14. References and evidence

- Test plan FOXTROT-TP-2026-001; intermediate report FOXTROT-IR-2026-001; four individual final reports and registers in the repository.
- [Original pptx2md repository](https://github.com/ssine/pptx2md); baseline source and packaging files in the Foxtrot repository.
- [University static testing lesson](https://okt.inf.szte.hu/tesztalap/gyakorlat/static/), [document review](https://okt.inf.szte.hu/tesztalap/gyakorlat/docrev/), [test automation](https://okt.inf.szte.hu/tesztalap/gyakorlat/auto/), [project requirements](https://okt.inf.szte.hu/tesztalap/gyakorlat/projekt/).
