# Final-stage lint analysis (TT-1)

| Field | Value |
|---|---|
| ID | FOXTROT-LINT-2026-002 |
| Baseline | aef7428e |
| Assigned owner | Chao Zhiyu |
| Actual analyst / effort | [record actual contributor and hours] |
| Execution date | 2026-12-10 |
| Analysis repository commit | `a6061e5218c7cd9518cb9d8f992afc8b442f1927` |
| Status | Final-stage execution completed; technical triage completed; team sign-off pending |

## 1. Approach

Pylint 4.1.3 (Astroid 4.4.0) and Flake8 7.5.0 were run on Python 3.12.10, Windows 10, against all ten Python files at baseline `aef7428e58b889ae608cbc12a7479a13c50e9c11`. The runner checks source content before and after the analysis. It preserved raw outputs, package inventories and command manifests in `analysis/raw/lint/final/`. See `analysis/config/lint/experiment.md`. Six initial configurations ran without Wand, followed by one Pylint run after installing Wand 0.6.13. All seven runs were marked usable. Pylint exit codes were 30 (full runs) and 6 (focused), Flake8 exit codes 1; these represent reported diagnostics, not execution failure. The converter was not executed.

## 2. Baseline and severity

The archived output contained 225 Pylint and 110 Flake8 diagnostics; the archived Pylint score was 6.94/10. The full row-level proposed classifications and per-rule counts are in `baseline-triage.csv` and `baseline-triage.md`. The fresh default Pylint output contains 228 diagnostics, including three additional E1307 string-format-type diagnostics; all other rule counts match the archive. The fresh Flake8 default run reproduces 110 diagnostics. The exact reason for the difference between the historical and fresh Pylint diagnostics is not established by counts alone; no source changes were made.

High = probable runtime defect; Medium = robustness/design issue; Low = style/documentation; Info = context/false positive; Critical = severe failure or security impact. No Critical was identified by the proposed triage. The following counts are the actual generated ledger's **proposed** severity totals, not human sign-off.

| Run | Total | Critical | High | Medium | Low | Info |
|---|---:|---:|---:|---:|---:|---:|
| Pylint default | 228 | 0 | 4 | 22 | 194 | 8 |
| Pylint 120 | 189 | 0 | 4 | 22 | 155 | 8 |
| Pylint focused | 50 | 0 | 4 | 20 | 18 | 8 |
| Flake8 default | 110 | 0 | 0 | 8 | 102 | 0 |
| Flake8 120 | 12 | 0 | 0 | 8 | 4 | 0 |
| Flake8 focused | 10 | 0 | 0 | 8 | 2 | 0 |
| Pylint with Wand | 226 | 0 | 4 | 22 | 194 | 6 |

Every diagnostic in every run is represented in `final-triage.generated.csv`; the proposed totals sum to 825 diagnostic occurrences across configurations, not 825 distinct defects. The authoritative unfiltered counts for this phase are 228 Pylint and 110 Flake8, with overlaps between tools. The working ledger `final-triage.csv` is the place to record accepted severity, dispositions, human review and reviewer names. Preserve the generated file as evidence and do not claim rule-level triage as individual human verification.

## 3. Configuration experiments

| Run | Total | Reduction from corresponding default | Interpretation |
|---|---:|---:|---|
| Pylint default | 228 | — | Fresh unfiltered reference |
| Pylint 120 | 189 | 39 (17.1%) | All C0301 diagnostics removed |
| Pylint focused E/W/F | 50 | 178 (78.1%) | Removes conventions/refactoring; not comprehensive |
| Pylint with Wand | 226 | 2 (0.9%) | Both E0401 imports disappear; other rule counts unchanged |
| Flake8 default | 110 | — | Reproduces intermediate count |
| Flake8 120 | 12 | 98 (89.1%) | Removes all E501 diagnostics |
| Flake8 focused | 10 | 100 (90.9%) | Keeps eight E722 and two E731 diagnostics; no E9/F diagnostics |

The repository's YAPF and isort configurations in `pyproject.toml` specify a 120-character line limit. The earlier statement that no line-length policy exists is corrected. The 120-character experiment aligns with that convention rather than hiding substantive errors. The eight bare exceptions and two lambda-assignment findings remain visible under focused Flake8. Pylint's focused profile retains error/warning diagnostics but drops useful design/resource warnings such as R0801 and R1732; use the complete ledger for coverage. Installing Wand demonstrates environment dependence of the two E0401 diagnostics, not availability of the native ImageMagick backend or successful WMF conversion. No decrease represents a source repair.

For routine follow-up, recommend Pylint and Flake8 at 120 characters, retain focused results for quick triage, and retain full default output and separate duplicate/complexity checks for coverage. Commands and exit codes are in `run-main.json` and `run-wand.json`.

Fresh Pylint scores: default 6.77/10; 120-character 7.22/10; focused 8.80/10; Wand 6.89/10. Scores across different profiles are not equivalent quality measures.

## 4. Detailed violation analysis

| Rule / location | Disposition and cause | Impact | Recommendation / approximate repair effort |
|---|---|---|---|
| E1307 multi_column.py:92 (three diagnostics) | Likely false positives: np.sum without axis reduces numeric arrays to scalars; Pylint infers ndarray | No runtime failure established | Clarify scalar return type or convert with float(); 0.25–0.5h |
| E0601 parser.py:173 | True; local Wand Image shadows PIL | PIL WMF path always fails before fallback | Alias imports; 0.5–1h |
| E0702 multi_column.py:166 | True, latent; tuple raised on invalid ncols | TypeError instead of ValueError when invalid direct call | Raise instance; 0.25h |
| E0702 multi_column.py:201 | True, latent; tuple raised in invalid count branch | Wrong exception, currently restricted by earlier branching | Raise ValueError; shared 0.25h |
| E0702 multi_column.py:205 | True, latent; tuple raised for unexpected index | Wrong exception if branch reached | Same correction; shared effort |
| E1111 outputter.py:107,110,112,114,116 | False positive in normal concrete formatter dispatch; base methods return None but subclasses return strings | Weak base interface if directly instantiated or incompletely subclassed | Use abstract methods and return annotations; 1–2h |
| E0401 image.py:33, parser.py:176 | Environment-dependent; optional Wand not installed | WMF fallback unavailable if needed; not unconditional defect | Install/document optional extra, preserve fallback; 1h |
| W0702/E722 parser.py:235 | True; bare except/pass | Silent omission including errors other than expected placeholder lookup | Narrow exception, log skipped content; 0.5h |
| E722 utils.py:70 | True; catches BaseException and rethrows original KeyError | Masks repair cause, catches interruptions | Catch expected errors and chain; 0.5h |
| W0718 log.py:28 | Accepted context; intentional logging handler boundary delegates handleError | No independent defect shown | Document/keep logging protocol; 0–0.25h |
| W0718 parser.py:175,182 | Broad fallback catches all ordinary exceptions | Conversion errors hidden or dropped | Catch known image/import/backend failures, retain diagnostic; 0.5–1h |
| W1514 entry.py:36 | True; text file has no explicit encoding | Portability for JSON text, potential encoding inconsistency | UTF-8 and parent creation; 0.25–0.5h |
| W1514 utils.py:39 | True; relationship XML open uses platform encoding | Unicode corruption or read failure possible | Read/write respecting XML encoding; use context manager; 0.5–1h |
| W291 outputter.py:372 | True style issue; trailing whitespace in YAML literal | Inconsistent generated header whitespace | Remove trailing whitespace; <0.25h |
| E501 __main__.py:44 | Policy-dependent; 112 characters, baseline limit 79 | No runtime risk; fits repo 120 convention | Set analyzer limit; <0.25h |
| R0801 multi_column.py:110–118/parser.py:197–205 | True shared shape loop, differing diagnostics | Maintenance divergence | Extract helper; 1–2h |

## 5. Low-severity sample and false positives

The fresh default run has fourteen Pylint E diagnostics: one E0601, three E0702, five E1111, two E0401 and three E1307. The source inspection supports the following dispositions: E0601 is a High source defect; E0702 is a genuine but latent rule violation (Medium); E1111 is a false positive for ordinary concrete formatter dispatch (Info; the incomplete base contract remains a design concern); E0401 is environment-dependent (Info); the three E1307 findings at multi_column.py:92 are assessed as likely false positives (Info), based on scalar reduction. `log.py:28` is an accepted logging-handler boundary pattern rather than a demonstrated defect.

The historical sample had 11 E diagnostics: 4 true rule violations, 5 concrete-dispatch false positives and 2 environment-dependent diagnostics. The refined false-positive proportion is 5/11 (45.5%), not an estimate of the full lint population. Do not mix policy-dependent style warnings or missing-dependency observations with false positives. Fresh default E diagnostics: 4 genuine rule violations, 5 concrete-dispatch false positives, 3 likely inference false positives, 2 environment-dependent. The 8/14 (57.1%) combined false-positive/likely false-positive proportion applies only to this error sample.

For the Low-severity sample, select the first diagnostic of each Low rule in sorted file/line/column order in each of the two default runs. Check its actual source and mark the corresponding IDs in the working CSV. Review all High findings and all exception/encoding/resource handling findings; copy the accepted decisions to repeated configuration occurrences only when their path, line, rule and message match. Retain the full classification of every row even when only a sample receives individual source verification. Record the actual reviewer and actual effort rather than attributing AI-assisted work to an absent member.

| Verification | Result |
|---|---|
| High E0601 | Static source review supports the finding: local Wand import shadows PIL Image |
| Three E1307 diagnostics | Three at multi_column.py:92, all ndarray versus f; likely false positives |
| W0702/W0718/W1514 and R1732 | AI-assisted source assessments recorded in working ledger; team validation pending |
| Low sample | First Low rule sample per tool inspected (27 rule samples); see working ledger; team validation pending |
| Wand before/after | Confirmed: E0401 count 2 → 0 |
| Reviewer / actual effort / MR | [record actual values] |

## 6. Revised working ledger

The original generated ledger remains unchanged. The following counts reflect AI-assisted source assessment, not human sign-off.

| Run | Total | Critical | High | Medium | Low | Info |
|---|---:|---:|---:|---:|---:|---:|
| pylint-default | 228 | 0 | 1 | 22 | 193 | 12 |
| pylint-120 | 189 | 0 | 1 | 22 | 154 | 12 |
| pylint-focused | 50 | 0 | 1 | 20 | 18 | 11 |
| flake8-default | 110 | 0 | 0 | 8 | 102 | 0 |
| flake8-120 | 12 | 0 | 0 | 8 | 4 | 0 |
| flake8-focused | 10 | 0 | 0 | 8 | 2 | 0 |
| pylint-wand | 226 | 0 | 1 | 22 | 193 | 10 |

All rows retain a severity and disposition; unsampled rows retain rule-level classification. Actual contributor and effort must be entered before closure.

## 7. Recommendations

Prioritize Image shadowing, narrow exception handling, explicit file encoding and context managers; correct tuple raises; align style configuration with repo convention, clarify docstrings and shared helper design. No production code is changed.
