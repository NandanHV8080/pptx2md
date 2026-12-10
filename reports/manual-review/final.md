# Manual code review: final-stage report (TT-5)

| Field | Value |
|---|---|
| ID | FOXTROT-MR-2026-002 |
| Baseline | aef7428e |
| Assigned reviewer | Nandan Hanumanthappa Veena |
| Date | 10 December 2026 (AI-assisted assessment); human date pending |
| Status | Technical source review and final tool cross-check complete; human sign-off pending |
| Actual effort | [record actual time in GitLab] |

## 1. Objective and method

Review the complete ten-module package and compare README.md, pyproject.toml and LICENSE with implementation. Static testing only: neither conversion nor functional tests were executed. The final manifests identify baseline aef7428e; the evidence ZIP has no Git history, so a local Git diff is required to verify source identity. The review expands the first-pass checklist in the test plan in response to instructor feedback. Read the source and follow call paths and data contracts, record anomalies even if no tool reported them, then compare with archived and new tool results. The archived reports were available during preparation, so this is not a blinded experiment. Human reviewers must verify each candidate against the cited source and record their own decisions. Distinguish source-level proof from dynamically observed failure; the latter is out of scope. Use severity from the test plan; repair estimates are approximate developer effort, not testing effort.

## 2. Review criteria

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

## 3. Coverage and observations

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


## 4. Finding register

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

## 5. Final comparison and quantitative summary

The evidence archive contains all three final reports, raw outputs and working ledgers. All final run manifests identify source baseline `aef7428e58b889ae608cbc12a7479a13c50e9c11`. Their analysis repository commits differ because reports were integrated sequentially. The archive is not a Git repository; local verification remains required.

| Area | Final evidence | Interpretation |
|---|---|---|
| Lint | 228 Pylint default, 189 at 120 chars, 50 focused, 226 after Wand; Flake8 110/12/10 | 825 occurrences across seven runs; formatting noise and environmental imports separated |
| Types/security | Mypy 110/284/279; Bandit 1/0 | 674 occurrences; strict adds 174, including three invalid raises; B110 retained in default |
| Complexity | 122 blocks, 16 B+, 5 C+; average 2.66; one R0801 group in each threshold run | Metrics are not defects; two manual within-file duplication concerns |

| Manual assessment category | All groups | Source-supported groups excluding candidates |
|---|---:|---:|
| Direct automated overlap | 12 | 12 |
| Partial automated overlap | 6 | 6 |
| Manual only | 16 | 14 |
| Total | 34 | 32 |

Two candidates (MR-18 and MR-23) are retained for further context validation and excluded from the source-supported subtotal. The source-supported groups have 5 High, 15 Medium and 12 Low severity; none Critical. Including both candidates yields 5 High, 17 Medium and 12 Low. These are AI-assisted assessment counts, not human acceptance counts. The 34 groups extend the earlier 30-group draft by MR-31–34. Grouping by review concern rather than unique runtime failure means e.g. MR-01/02 and MR-03/07 are related but separate mechanisms. Do not combine with raw tool counts or claim a false-negative rate from this selected review population.

### 5.1 Corrections and cross-tool agreement

- MR-01 precedes MR-02 in the conversion path; Quarto is not proven functional merely because its formatter expects nested columns. Neither defect was executed. MR-02 has a direct Mypy symptom; MR-01 has no direct diagnostic.
- E0601 establishes the local Image shadowing defect (MR-03). Installing Wand removes two E0401 diagnostics but does not repair shadowing or establish native ImageMagick availability.
- E0702 and strict Mypy misc agree on three tuple raises (MR-06). These are genuine latent violations; the internal caller normally constrains column counts, but direct invalid calls can reach the first raise.
- Eight bare except clauses (MR-05) are detected by Flake8; Pylint reports seven and Bandit reports one B110. Bandit Low/High confidence is distinct from project Medium robustness severity. Zero focused results is not proof of security.
- Five E1111 diagnostics are false alarms for normal concrete formatter dispatch; the silent base put_table method remains a separate real omission (MR-04). Three E1307 diagnostics at multi_column.py:92 are likely NumPy scalar inference false positives, not the logging issue in MR-15.
- The 73 union-attr findings per Mypy run are conditional inference limitations, not unconditional false positives. Enum tag/class invariants remain unenforced (MR-12). The two attr-defined messages are cascading from the factory-as-type annotation (MR-30).
- The R0801 raw output attributes the group to __main__.py:1 as reporting location, but the actual matching files are multi_column.py and parser.py (MR-14). Both thresholds report the same group. Within-file duplicate dispatch and renderer helpers (MR-11) are manual observations already documented in the complexity report, not automated discoveries.
- MR-24 contains both automated formatting findings and manually identified wording inconsistencies. MR-28 was also documented by manual dependency review, not an automated rule. MR-33/34 are typing weaknesses rather than runtime defects.

## 6. Checklist coverage evidence

All sixteen criteria were applied as a structured source review. The matrix records concrete evidence and scope, not a blanket pass/fail for the entire codebase. `review-checklist.csv` provides human decision fields.

| Criterion | Scope inspected | Evidence |
|---|---|---|
| RC-01 | CLI/help identifiers, Gaussian names and style | MR-21, MR-24 |
| RC-02 | 120-character configuration, hanging indent and whitespace | MR-24 |
| RC-03 | Missing docstrings, commented code, template defaults | MR-21, MR-24, MR-25, MR-29 |
| RC-04 | Formatter methods and parser/control responsibilities | MR-04, MR-29 |
| RC-05 | Model tags, callbacks, Path and inferred list types | MR-01, MR-02, MR-08, MR-09, MR-12, MR-14, MR-20, MR-30, MR-33, MR-34 |
| RC-06 | Optional paths, page/width bounds, title lines, numerical inputs | MR-09, MR-19, MR-23, MR-27, MR-32 |
| RC-07 | Bare handlers, invalid raises, WMF fallback | MR-03, MR-05, MR-06 |
| RC-08 | File lifecycle, temp cleanup, relative paths and state | MR-08, MR-17, MR-31, MR-32 |
| RC-09 | Output escaping and hyperlink interpolation; no exploit testing | MR-18 (candidate) |
| RC-10 | Cross-file and within-file repeated code | MR-11, MR-14 |
| RC-11 | Unused helper, comments and covariance variables | MR-21 |
| RC-12 | CLI flags, format precedence and documented defaults | MR-07, MR-13, MR-19 |
| RC-13 | Optional Wand/backend, encoding and OS paths | MR-03, MR-16, MR-17, MR-32 |
| RC-14 | Callback binding, shape assignment, state and control flow | MR-01, MR-02, MR-06, MR-10, MR-22, MR-23, MR-26, MR-27, MR-31, MR-32 |
| RC-15 | Logging calls, silent exceptions, print vs logger | MR-05, MR-14, MR-15, MR-22 |
| RC-16 | README format support, API fields, license and template | MR-04, MR-07, MR-13, MR-16, MR-18, MR-24, MR-25, MR-26, MR-28 |

## 7. Priority recommendations

1. High: correct multi-column callback binding and nested column traversal, fix WMF shadowing and honor the disable flag, and repair Path handling in recovery (MR-01/02/03/07/08).
2. Medium: narrow exception handlers and fix tuple raises, validate optional paths/CLI flags, handle missing tables and grouped shapes, correct relative image path construction, strengthen model invariants and verify numerical units/escaping (MR-04/05/06/09/10/12/13/17/18/19/23/26/27/30/32).
3. Low: reduce duplication, improve logging, annotate inferred types, remove obsolete code, clarify templates and accessibility, reconcile license metadata, improve naming/formatting/documentation. Repair estimates are approximate and overlap; not actual testing effort.

## 8. Human verification and closure record

The supplied three final reports still contain actual analyst/reviewer/effort placeholders; all reviewer columns in their working triage registers are empty. This review does not certify human sign-off or actual issue closure. Complete the records honestly, including any team-leader substitutions. The archive confirms the files exist but does not itself prove all merge statuses. The previous terminal transcript confirms types/security integration at f02a906; verify the other merges in GitLab. No application execution or source modifications were performed as part of this review.

| Item | Actual result / evidence |
|---|---|
| Human reviewer / date | [record actual reviewer and date] |
| Human decisions | [complete review-findings.csv and review-checklist.csv] |
| Accepted / rejected / deferred groups | [count actual decisions, with reasons] |
| Accepted direct / partial / manual-only counts | [derive from accepted groups] |
| Lint report merge | [record commit / MR] |
| Types-security report merge | f02a906 (terminal evidence); [MR number] |
| Complexity report merge | [record commit / MR] |
| Baseline source comparison | [record actual git diff result] |
| Estimated testing effort | 4 hours |
| Actual testing effort | [record actual hours] |
| Manual review merge | [record MR after merge] |

## References

- Test plan FOXTROT-TP-2026-001 and intermediate report FOXTROT-IR-2026-001.
- `reports/lint/final.md`, `reports/types-security/final.md`, `reports/complexity/final.md` and respective final-triage.csv files.
- `analysis/raw/{lint,types-security,complexity}/final/` (archive paths are rooted at raw/).
- Source package, README.md, pyproject.toml and LICENSE in manual-review-evidence.zip.
- https://okt.inf.szte.hu/tesztalap/gyakorlat/static/ and https://okt.inf.szte.hu/tesztalap/gyakorlat/docrev/ (course references retained from plan).
