# PPTX2MD — Static Code Analysis & Software Quality Assessment

**Software Testing course project · BSc Computer Science · University of Szeged**

A reproducible, evidence-driven assessment of the open-source [pptx2md](https://github.com/ssine/pptx2md) Python converter (version 2.0.6). This project investigates code quality, maintainability, type safety, reliability and basic security through automated static analysis and checklist-based source code review.

**Portfolio focus:** software quality assurance, test planning, Python automation, diagnostic triage, defect analysis and reproducible technical reporting.

> This repository contains the original application under test alongside the assessment work. The project is a static-testing exercise, not a new implementation of the converter or a release containing defect fixes.

## Project at a glance

| Scope | Recorded result |
| --- | ---: |
| Python modules assessed | 10 |
| Lines of code (Radon LOC) | 1,469 |
| Static analysis tools | 5 |
| Final analyzer configurations executed | 19 |
| Source-review concern groups | 34 |
| Source-supported concern groups | 32 |
| High-priority source-supported groups | 5 |
| Source-supported groups missed by selected automated checks | 14 |

The assessment combined automated diagnostics with source inspection to distinguish genuine code concerns from false positives, environmental issues, policy-dependent warnings and cascading type errors.

## My role

**Nandan Hanumanthappa Veena — Team Leader / Test Manager (Team Foxtrot)**

My documented responsibilities included:

- Defining the test scope, objectives, review criteria and test plan.
- Setting up the repository and Python analysis environment.
- Executing the initial lint, type-checking, security, complexity and duplication analyses across the complete source package.
- Inspecting source code and cross-checking automated findings against implementation and documented behavior.
- Coordinating analysis evidence, diagnostic triage and reporting.
- Preparing the intermediate report and leading consolidation of the final assessment and prioritized recommendations.

The final deliverables represent the course team's assessment, including AI-assisted source review and triage. The archived reports distinguish proposed assessments from recorded human verification.

## Testing methodology

| Quality area | Tools / approach | Purpose |
| --- | --- | --- |
| Code quality and style | Pylint, Flake8 | Identify code smells, exception-handling problems, formatting violations and possible defects. |
| Type safety | Mypy | Compare default and strict checking; investigate annotation gaps, inconsistent contracts and inference limitations. |
| Basic security | Bandit | Identify security-related code patterns and assess their context and confidence. |
| Complexity and duplication | Radon, Pylint | Measure cyclomatic complexity, maintainability and repeated code to prioritize review. |
| Manual source review | 16-criterion checklist | Trace call paths, data models, configuration, boundary conditions, resource handling and documentation consistency. |

### Analysis workflow

1. Establish a fixed software baseline and install versioned analysis tools.
2. Execute full baseline scans and archive raw outputs.
3. Compare alternative rule sets, strictness levels and severity thresholds.
4. Classify diagnostics and investigate root causes in source code.
5. Cross-check automated findings with manual review.
6. Prioritize recommendations, consolidate evidence and document limitations.

The shared [Python analysis runner](analysis/scripts/final_analysis.py) records analyzer commands, tool versions, environment information, exit codes, stdout and stderr. It also generates CSV triage registers and Markdown summaries.

## Key results

| Analysis | Default / full result | Configuration experiment |
| --- | ---: | --- |
| Pylint | 228 diagnostics | 189 at 120-character line length; 50 using focused E/W/F rules |
| Flake8 | 110 diagnostics | 12 at 120-character line length; 10 using focused rules |
| Mypy | 110 errors | 284 in strict mode; 279 with external import diagnostics filtered |
| Bandit | 1 finding (Low severity, High confidence) | 0 reported under Medium+ severity / High confidence filtering |
| Radon | 122 analyzed blocks | 5 C/D complexity hotspots; average complexity 2.66 |
| Pylint duplication | 1 cross-file duplication group | Same group at both 3- and 4-line thresholds |

These are recorded analyzer outputs from the final assessment, not counts of unique or dynamically reproduced bugs. Filtering changes what is reported; it does not repair the software. In particular, the focused Bandit result does not establish that the application is secure.

Of the 32 source-supported concern groups identified during the assessment, **5 were rated High, 15 Medium and 12 Low**. Two further concern groups remained contextual candidates. Fourteen source-supported groups had no matching automated diagnostic in the selected runs, demonstrating the value of combining tools with manual review.

## Selected findings and recommendations

| Finding | Source area | Suggested improvement |
| --- | --- | --- |
| Multi-column callback binds an argument twice | [parser.py](pptx2md/parser.py), [multi_column.py](pptx2md/multi_column.py) | Correct callback binding and define an explicit callable contract. |
| Nested column data conflicts with the model and formatter assumptions | [types.py](pptx2md/types.py), [outputter.py](pptx2md/outputter.py) | Correct nested types and normalize traversal in formatters. |
| Pillow/Wand image-name shadowing affects WMF conversion | [parser.py](pptx2md/parser.py) | Alias image imports and handle fallback explicitly. |
| WMF-disabling configuration is accepted but not honored | [parser.py](pptx2md/parser.py), [types.py](pptx2md/types.py) | Respect the flag before entering image conversion. |
| Corrupted-presentation recovery assumes a string path | [utils.py](pptx2md/utils.py), [entry.py](pptx2md/entry.py) | Use pathlib consistently in recovery and preserve exception context. |

These five High-priority groups are source-level findings, with runtime impact inferred from the implementation. The course scope did not include reproducing failures or implementing repairs.

## Reports and evidence

All destinations below are files or directories in this GitHub repository.

| Deliverable | Contents |
| --- | --- |
| [Final consolidated report](reports/final-report.md) | Methodology, results, findings, recommendations and limitations |
| [Lint analysis](reports/lint/final.md) | Pylint and Flake8 comparison, diagnostic interpretation |
| [Type and security analysis](reports/types-security/final.md) | Mypy strictness experiments and Bandit assessment |
| [Complexity and duplication analysis](reports/complexity/final.md) | Radon metrics and hotspot prioritization |
| [Manual review](reports/manual-review/final.md) | Checklist-based source review and automated-tool cross-check |
| [Review findings register](reports/manual-review/review-findings.csv) | Structured source-review findings |
| [Raw analyzer evidence](analysis/raw/) | Original outputs, environment inventories and execution manifests |
| [Experiment configurations](analysis/config/) | Rationale for analyzer rule and threshold comparisons |

The reports are preserved academic evidence; some historical references within them may point to coursework records that are not publicly available. The analysis evidence itself is available here.

## Repository structure

```text
pptx2md/
├── pptx2md/                 # Original application under test
│   ├── __main__.py           # Command-line interface
│   ├── entry.py              # Conversion orchestration
│   ├── parser.py             # Slide content extraction
│   ├── types.py              # Pydantic configuration and data models
│   ├── outputter.py          # Output formatters
│   ├── multi_column.py       # Column layout detection
│   └── ...                  # Image, logging and utility modules
├── analysis/
│   ├── config/              # Analysis experiment definitions
│   ├── raw/                 # Raw diagnostics and execution manifests
│   ├── scripts/             # Reproducible analysis runner
│   └── requirements.txt     # Pinned analysis tool versions
├── reports/                 # Final reports and structured triage registers
├── pyproject.toml           # Package configuration and dependencies
├── poetry.lock              # Dependency lock file
└── LICENSE
```

## Reproduce the analysis

The documented final runs used **Python 3.12.10 on Windows 10**. Use a virtual environment and install the local source package rather than downloading a newer release from PyPI.

```bash
git clone https://github.com/NandanHV8080/pptx2md.git
cd pptx2md
python -m venv .venv

# Activate the environment (Git Bash on Windows)
source .venv/Scripts/activate
# On Linux/macOS, use: source .venv/bin/activate

python -m pip install -e .
python -m pip install -r analysis/requirements.txt
```

Run individual static checks:

```bash
python -m pylint pptx2md --reports=y
python -m flake8 pptx2md --count --statistics
python -m mypy pptx2md
python -m mypy --strict pptx2md
python -m bandit -r pptx2md
python -m radon cc -s -a pptx2md
python -m radon mi -s pptx2md
```

For the full set of historical experiments, use the analysis runner in a **disposable clone** to avoid overwriting archived evidence. The runner verifies the exact original baseline, including the original README, so restore that file in the disposable clone before running the experiments:

```bash
git restore --source=aef7428e -- README.md

# Initial lint runs, before installing Wand
python analysis/scripts/final_analysis.py run lint

# Optional dependency experiment and remaining configurations
python -m pip install "wand==0.6.13"
python analysis/scripts/final_analysis.py run lint --variant wand
python analysis/scripts/final_analysis.py run types-security
python analysis/scripts/final_analysis.py run complexity
```

Analyzer diagnostic exit codes are expected. Exact results can vary with platform, Python version and dependency versions. The committed manifests under [analysis/raw](analysis/raw/) document the historical environment and commands.

## Application under test

PPTX2MD converts PowerPoint `.pptx` presentations into text-based document formats. Its implementation includes parsing of headings, lists, rich text, tables, images and presenter notes; configurable title matching; and Markdown, TiddlyWiki, Madoko, Quarto and JSON output paths.

The CLI and Python API are exposed through the original package.

```bash
# After installing the local package
pptx2md --help
pptx2md presentation.pptx -o output.md -i img
```

```python
from pathlib import Path
from pptx2md import ConversionConfig, convert

convert(
    ConversionConfig(
        pptx_path=Path("presentation.pptx"),
        output_path=Path("output.md"),
        image_dir=Path("img"),
        disable_notes=True,
    )
)
```

The usage examples describe the original interface; conversion behavior and output fidelity were not dynamically verified in this assessment. See the [original project documentation](https://github.com/ssine/pptx2md) for its full feature set.

## Scope and limitations

- Static analysis and source review only; no unit, integration, functional, performance or usability testing was performed.
- No dependency vulnerability audit or exploit testing was performed.
- Recommendations are proposed improvements, not implemented fixes.
- Historical reports preserve their original evidence, including any pending reviewer or administrative records.

## Attribution and license

The original PPTX2MD application was developed by **Liu Siyao** ([ssine/pptx2md](https://github.com/ssine/pptx2md)). Original copyright notices are retained. The source and included [LICENSE](LICENSE) specify Apache License 2.0; the assessed package metadata contains an inconsistent MIT license declaration, recorded as a review finding.

The software quality assessment, accompanying analysis artifacts and reports were prepared as part of the Software Testing course at the University of Szeged by Team Foxtrot.
