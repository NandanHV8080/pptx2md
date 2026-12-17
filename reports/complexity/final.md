# Final-stage complexity and duplication analysis (TT-4)

| Field | Value |
|---|---|
| ID | FOXTROT-CX-2026-002 |
| Baseline | aef7428e |
| Assigned owner | Xia Xiaoxue |
| Actual analyst / effort | Pending team leader confirmation from GitLab records |
| Human reviewer | Xia Xiaoxue (verified 2026-12-17) |
| Execution date | 2026-12-10 12:51:05 UTC |
| Execution repository commit | f02a9061ef3d388592975a60bd8d163e26d0d4e0 |
| Status | Technical analysis complete; human verification by Xia Xiaoxue completed (2026-12-17); analyst/effort confirmation and merge pending |

## 1. Method and experiments

Radon 6.0.1 and Pylint 4.1.3 were verified in the final execution manifest. Python 3.12.10 on Windows 10; source baseline aef7428e58b889ae608cbc12a7479a13c50e9c11. All seven runs were usable and all stderr files empty. Radon returned 0; Pylint returned 8 (refactor diagnostic). Run `python analysis/scripts/final_analysis.py run complexity` from repo root. Preserve the existing baseline files; new outputs and metadata are under `analysis/raw/complexity/final/`. Compare all CC grades with B+ and C+ views, and Pylint duplicate threshold 4 vs 3. Use the same source and tool versions. No application execution. Complexity metrics are indicators, not bugs; use project Medium for C/D and Low for duplication/MI concern. For each additional duplicate group record both locations, code purpose, severity, true/shared vs incidental boilerplate, recommendation and estimated repair effort.

## 2. Final size and maintainability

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

Radon raw also gives 988 LLOC, 161 comment lines, 175 single-line comments, 3 multiline strings and 308 blank lines. Comment ratio 161/1469 = 11.0%. MI A starts above 19; outputter.py is only 1.19 above that boundary. This does not imply other modules are defect-free. All values verified against fresh `analysis/raw/complexity/final/radon-raw.txt` and `radon-mi.txt`; unchanged from baseline.

## 3. Final cyclomatic complexity

| Grade | Range | Blocks | Share |
|---|---|---:|---:|
| A | 1–5 | 106 | 86.9% |
| B | 6–10 | 11 | 9.0% |
| C | 11–20 | 4 | 3.3% |
| D | 21–30 | 1 | 0.8% |
| E/F | 31+ | 0 | 0% |
| Total | | 122 | 100% |

Average reported complexity A (2.66). Radon includes classes and methods as blocks; nested helper complexity should not be assumed included in parent grade. Fresh B+ contains 16 blocks (13.1% of all blocks); C+ contains 5 (4.1%). The average reported by Radon is 2.6557377049180326. Both filtered results agree with the baseline.

### 3.1 Five C+ hotspots

| Location | CC / severity | Why complex and impact | Cross-check and recommended change / approximate repair effort |
|---|---|---|---|
| outputter.py:33–82 Formatter.output | D 27 / Medium | Slide-type branches, element dispatch, title dedup, list transitions, notes, separators and resource closing in one method. Data model and output responsibilities mixed; tests would need many branches. | MR-02/12; Mypy union-attr; extract slide traversal and shared dispatch, typed elements, context manager; 3–5h |
| multi_column.py:146–207 assign_shapes | C 16 / Medium | 1/2/3-column branches, placeholder/title handling, overlap computation, max index and nested branch dispatch. Flattened shapes used only in one branch. | MR-06/10/23; E0702 x3; split parameter validation and assignment, use flattened list; 2–4h |
| parser.py:210–238 process_shapes | C 14 / Medium | Dispatch among title/text/image/table and placeholder fallback; nested picture handling; silent exception path. | MR-05 and Bandit B110, Mypy narrow list; split shape classification and recovery; 2–3h |
| outputter.py:300–366 QuartoFormatter.output | C 12 / Medium | Nested put_elements helper plus column layout, notes and slide separators. Duplicate dispatch inside helper has additional complexity not captured by parent score. | MR-02/11/12; mypy arg-type at 353; share dispatch helper, separate column layout; 3–5h (overlaps Formatter.output refactor) |
| parser.py:241–277 parse | C 12 / Medium | Page filtering, sorting/recovery, multi-column branch, fallback parsing, notes extraction. | MR-01/05/15; W0702 and mypy assignment; isolate normal and fallback parsing and typed callable; 2–3h |

These are maintainability findings confirmed by fresh metrics; no dynamic failure claimed solely from high complexity.

### 3.2 All eleven grade B blocks

| File | Block (line) | CC | Interpretation |
|---|---|---:|---|
| entry.py | convert (25) | 6 | Format and JSON dispatch; watch conflicting flags |
| multi_column.py | is_two_column_text (123) | 8 | Shape/layout filtering, centroid calculation |
| multi_column.py | fit_column_model (64) | 7 | Three fitting attempts and threshold selection; inspect error recovery |
| outputter.py | Formatter.get_formatted_runs (99) | 9 | Conditional escaping, hyperlinks, style and color; style precedence |
| parser.py | is_accent (78) | 10 | Long compound accent/theme test; simplify membership test |
| parser.py | get_text_runs (95) | 8 | Per-run styling and hyperlink fallback |
| parser.py | is_title (50) | 6 | Placeholder classification; could use set membership |
| parser.py | process_text_blocks (129) | 6 | Repeated list/paragraph loops |
| parser.py | process_picture (147) | 6 | Image writing and nested fallbacks; significant defect despite B rating |
| utils.py | fix_null_rels (28) | 6 | Archive extraction, editing, recreation and cleanup |
| utils.py | load_pptx (56) | 6 | Existence checks and corrupt link fallback |

Grade B is not automatically a violation. Inspect process_picture and fix_null_rels as risk-based priorities independently of the threshold.

## 4. Duplicate-code analysis

Both fresh R0801 outputs are byte-identical and reproduce the archived group: `multi_column.py:[110:118]` and `parser.py:[197:205]`. The displayed eight shared lines (one-based lines 111–118 and 198–205) walk shape lists, recursively flatten groups and catch exceptions. The logging behavior differs immediately after the shared portion. Low severity, genuine maintenance duplication; centralize a typed helper (1–2h). Counting both copies gives a rough 16/983 = 1.6% of SLOC, not a standardized clone-coverage metric. Pylint's duplicate-only score is not a full lint score.

Independent within-file duplication: `outputter.py:46–72` vs `310–336` repeats 27 lines of element dispatch; Markdown and Quarto formatter implementations also repeat methods (`165–201`, `387–423`, and similarly `put_title` at `162–163`/`384–385` plus overlapping helpers in `MadokoFormatter` at `253–290`). These are two separate manually identified within-file duplication concerns. Pylint's cross-file duplicate check does not exhaustively detect within-file duplication. Low severity, genuine maintainability concern; extract shared methods (3–5h, overlaps hotspot repair). See MR-11 and MR-14.

## 5. Final experiment results

| Run | Actual result | Interpretation |
|---|---|---|
| Full CC | 122 blocks; A 106, B 11, C 4, D 1; average 2.66 | Baseline reproduced |
| B+ | 16 blocks | Review scope reduced 86.9%; includes 11 B-grade blocks |
| C+ | 5 blocks | Review scope reduced 95.9%; concentrates on main hotspots |
| MI + size | 10 grade-A modules; 1469 LOC, 983 SLOC | Baseline reproduced; outputter.py remains close to B boundary |
| Duplication min 4 | 1 R0801 group | Same cross-file ungrouping clone as baseline |
| Duplication min 3 | 1 R0801 group | Identical output; no additional groups |

The lower threshold yielded no extra reported group, so retain 4 as the normal setting. This does not show that short clones are absent: the detector applies other similarity rules and does not exhaustively detect within-file duplication. Both R0801 occurrences refer to the same group, not two defects. The tool reports the diagnostic at __main__.py:1, but the actual clone is in multi_column.py and parser.py.

## 6. Triage and recommendations

The working `final-triage.csv` preserves both R0801 occurrences and annotates the actual matched ranges. `hotspot-triage.csv` records the five C+ hotspots (Medium), eleven B-grade blocks (Info, screening observations), the low MI concern in outputter.py (Low), and two manual within-file duplication concerns (Low). The cross-file duplicate is Low. These categories overlap; do not sum them as unique defects. The original automated CSV is unchanged. The initial AI-assisted static assessment was verified against the raw outputs and `pptx2md` source code by Xia Xiaoxue on 2026-12-17, with reviewer decisions recorded in `final-triage.csv` and `hotspot-triage.csv`.

Prioritize shared element dispatch and smaller formatter responsibilities, then shape classification, multi-column assignment and error recovery. Use a single shared ungrouping helper with consistent logging. Review lower-complexity functions when other evidence indicates correctness risk. Repair effort estimates in section 3 overlap and must not be added without estimating shared refactoring work. No source fixes or dynamic tests are part of this analysis.

## 7. Evidence and exit conditions

- Raw outputs, package inventory and exact commands: `analysis/raw/complexity/final/`.
- Original automatic register: `reports/complexity/final-triage.generated.csv`.
- Refined duplicate register: `reports/complexity/final-triage.csv`.
- Hotspot and manual metric register: `reports/complexity/hotspot-triage.csv`.
- Historical baseline registers retained separately.

Technical exit evidence: all five C+ hotspots explained, both duplicate runs reviewed, within-file duplication recorded, and recommendations and severity classifications supplied. Administrative exit conditions: human verification by Xia Xiaoxue completed on 2026-12-17; confirm actual analyst/hours from GitLab records, unchanged source via Git diff, and merge request before closing the issue.
