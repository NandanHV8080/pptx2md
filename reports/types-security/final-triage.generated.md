# Final configuration diagnostic counts

Each run is counted separately; do not add them as unique defects. Severity is proposed until human review.

| Run | Total | Critical | High | Medium | Low | Info |
|---|---:|---:|---:|---:|---:|---:|
| mypy-default | 110 | 0 | 2 | 100 | 0 | 8 |
| mypy-strict | 284 | 0 | 2 | 274 | 0 | 8 |
| mypy-strict-filtered | 279 | 0 | 2 | 274 | 0 | 3 |
| bandit-default | 1 | 0 | 0 | 1 | 0 | 0 |
| bandit-focused | 0 | 0 | 0 | 0 | 0 | 0 |

## mypy-default: rules

| Rule | Count |
|---|---:|
| arg-type | 17 |
| assignment | 4 |
| attr-defined | 2 |
| import-untyped | 5 |
| list-item | 2 |
| operator | 1 |
| return-value | 2 |
| union-attr | 73 |
| valid-type | 3 |
| var-annotated | 1 |

## mypy-strict: rules

| Rule | Count |
|---|---:|
| arg-type | 17 |
| assignment | 5 |
| attr-defined | 2 |
| import-untyped | 5 |
| list-item | 2 |
| misc | 3 |
| no-untyped-call | 74 |
| no-untyped-def | 94 |
| operator | 1 |
| return-value | 2 |
| type-arg | 1 |
| union-attr | 73 |
| valid-type | 3 |
| var-annotated | 2 |

## mypy-strict-filtered: rules

| Rule | Count |
|---|---:|
| arg-type | 17 |
| assignment | 5 |
| attr-defined | 2 |
| list-item | 2 |
| misc | 3 |
| no-untyped-call | 74 |
| no-untyped-def | 94 |
| operator | 1 |
| return-value | 2 |
| type-arg | 1 |
| union-attr | 73 |
| valid-type | 3 |
| var-annotated | 2 |

## bandit-default: rules

| Rule | Count |
|---|---:|
| B110 | 1 |

## bandit-focused: rules

| Rule | Count |
|---|---:|
