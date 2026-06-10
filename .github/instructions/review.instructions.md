---
applyTo: "**/*.py"
---

# Error-Handling Review

When reviewing Python code in this repository, focus ONLY on error handling. Flag the following patterns and ignore everything else:

- Bare `except:` clauses that swallow all exceptions, including `KeyboardInterrupt`
- `except` blocks that catch broadly (`except Exception`) and silently `pass`
- Functions that can receive `None` or missing values but do not guard against them before use
- Operations that assume a dict key or list item exists without checking
- Missing input validation on public functions (e.g. negative or zero quantities, out-of-range percentages)
- Error conditions returned ambiguously (e.g. returning `None` for multiple different failure cases)

For each finding, name the file and function, state the risk in one sentence, and suggest the minimal fix. Do not comment on naming, formatting, documentation, or performance.