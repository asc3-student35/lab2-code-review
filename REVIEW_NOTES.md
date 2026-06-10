# Lab 2 - Code Review Notes


## /fix baseline (orders.py)

Copilot found (process_order):
1. quantity not validated (negative qty increases stock)
2. coupon_percent only checked > 0, not capped (over-100% goes negative)
3. None return for low stock is ambiguous
4. base price hard-coded 9.99 (magic number / default)
5. line 17 "* 1.07" flagged as magic number
6. float math for money
7. order of operations implicit
8. updateStock is camelCase, rest is snake_case (inconsistent naming)
9. get_stock can return None, then "stock < quantity" crashes (TypeError)

Cross-file context needed to see:
- #8 naming: need to open inventory.py to confirm the real method name
- The "* 1.07" on line 17 vs TAX_RATE in pricing.py — can't see double-tax from one file

## #codebase review
orders.py:
- double tax: calculate_price already adds TAX_RATE, then line 17 does * 1.07 again -> inflated total (LATENT BUG)
- get_stock can return None -> None < quantity crashes (TypeError)
- base 9.99 hard-coded
- no quantity / coupon validation
- bulk_order: mutable default items=[]
- bulk_order: bare except: pass hides errors
utils.py:
- calculate_discount divides by 10000, should be 100 -> discount 100x too small (LATENT BUG)
- unused_helper = dead code
pricing.py:
- print on exact float == 100.00 (smell, low impact)
inventory.py:
- __init__(items=[]) mutable default -> shared state
- updateStock camelCase, inconsistent with snake_case
- "guard duplicate names" = invented requirement, likely REJECT
tests:
- too shallow, miss double-tax and discount bug; bulk_order untested
Compared to /fix baseline:
- NEW from #codebase: double-tax confirmed (tax in 2 places), ÷10000 discount bug, mutable default in inventory, dead code in utils
- /fix only: order-of-operations comment, float-money comment (didn't reappear strongly)
- lesson: cross-file bugs (double tax, discount math) only showed once scope was the whole repo.

## /doc corrections
calculate_discount (utils.py):
- Copilot wrote "percentage discount" but code divides by 10000, not 100.
- Docstring matched the NAME, not the code (the /doc trap). Edited docstring to tell the truth.
- This mismatch = the bug finding. Code fix (÷10000 -> ÷100) deferred to Accept/Modify/Reject.
format_currency (utils.py):
- Docstring says "rounded to two decimal places" but str(round(x,2)) drops trailing zeros
 -> round(2.5,2) gives "$2.5" not "$2.50". Minor finding, fix later with f"${amount:.2f}".

## /explain interrogations

Suggestion: line 17 "total = total * 1.07" double-taxes the order.

Explanation Copilot gave:
- calculate_price already applies TAX_RATE (8%) inside pricing.py
- then orders.py line 17 applies 1.07 (7%) again
- net effect S * 1.08 * 1.07 -> taxed twice, at two different rates (8% then 7%)
- correct: tax once. Recommended: delete line 17, keep tax in calculate_price.

Convinced? YES. Traced real code in pricing.py + orders.py; I confirmed both tax spots myself.
Decision: ACCEPT -> delete line 17 in the Accept/Modify/Reject step.

## Decisions
### Issue: double tax in process_order
- File/line: orders.py line 17
- Suggestion: remove "total = total * 1.07" (calculate_price already adds tax)
- Decision: accept
- Reasoning: confirmed via /explain — tax applied twice (8% then 7%). Delete line, keep tax in pricing.py.

### Issue: calculate_discount divides by 10000
- File/line: utils.py, calculate_discount
- Suggestion: change /10000 to /100
- Decision: accept
- Reasoning: 15% input gave 0.15% off. Wrong percent math. Fix divisor to /100.

### Issue: add_item should guard against duplicate names
- File/line: inventory.py, add_item
- Suggestion: reject duplicate item names
- Decision: reject
- Reasoning: nobody asked for dedup behavior. Inventing a requirement = scope creep. Leave as is.

## Refinement

Target: bulk_order mutable default + bare except.

First version (Copilot): fixed items=[] -> items=None with None check (correct),
but kept the bare "except: pass" that swallows all errors.

What was wrong: bare except hides real failures (e.g. malformed item dict),
which is the anti-pattern we flagged in the #codebase review.

Refinement prompt structure that fixed it (3 parts):
1. what was right - "items=None fix is correct, keep it"
2. what was wrong - "you left the bare except: pass"
3. constraint - "skip only items missing name/qty, keep returning the list so callers/tests still pass"

Result: kept the None fix, removed try/except, added "if name/qty not in item: continue".
Note: behavior now skips malformed items silently instead of swallowing everything - an improvement, more predictable.

## PR review vs Chat review
PR review (Copilot on the PR):
- Scope: only the 1-file diff (format_currency change) + nearby code.
- What it caught: focused on the changed function. [fill in Copilot's actual comment - e.g. "no issues" or a small nit like negative-amount handling / type hint].
- Blind to: the rest of the repo. It never mentioned the double-tax bug, the ÷10000 discount, mutable defaults, or bare except - because none of those were in the diff.
Chat #codebase review (earlier):
- Scope: whole repository.
- What it caught: the big cross-file bugs - double tax (tax in 2 places), ÷10000 discount, mutable defaults in inventory + orders, bare except, dead code.
- Blind to: the intent of any specific change. It reviews the repo as-is, not "what does this PR do".
Why each caught what it caught:
- PR review is diff-scoped: deep on the change, narrow on everything else. Great for "is this change safe", useless for "is the whole repo healthy".
- Chat #codebase is repo-scoped: wide on systemic issues, no notion of a specific change. Great for an inherited-codebase triage, weak for reviewing one focused edit.
- Takeaway: pick the scope to the question. Reviewing a PR -> PR review. Auditing a codebase -> #codebase. For important work, run both.

## Instructions-file impact

Setup: .github/instructions/review.instructions.md, applyTo "**/*.py", scoped to error handling only, explicitly "ignore naming/formatting/docs/performance".

Test 1 - broad prompt ("correctness, consistency, code quality, documentation"):
- Copilot read the file (visible in trace) but the scoping did NOT take.
- Output = full wide review, all categories present (docs, naming, dead code, float-equality) - all the things the file said to ignore.
- Only effect: error-handling findings slightly sharper.
- Cause: broad prompt overrode the narrow file ("review for everything and also X" -> "everything").

Test 2 - neutral prompt ("Review this repository."):
- File bit harder. Output ordered by SEVERITY, and all the High items were error-handling (None->TypeError, no qty validation, mutable default).
- It even acknowledged my fix: "now avoids broad exception swallowing, but still assumes dict-like entries" - pointed at the remaining error-handling gap (non-dict bulk items).
- BUT other concerns (naming, print side-effect, stale docstring, dead code, README) were still listed, just demoted to Medium/Low. Not suppressed.

Conclusion on reliability:
- Instruction-scoped reviews shift EMPHASIS, not MEMBERSHIP. They re-order and re-prioritize toward the target concern; they do NOT reliably exclude other concerns, even when told to.
- Strength of steering depends on the prompt. A broad prompt cancels the file; a neutral prompt lets it lead.
- For a truly narrow review, the prompt AND the file must agree, and even then expect demoted-not-removed other findings.
- Was it worth it? For getting error handling to the top: yes (Test 2 surfaced the real High-severity bugs first). For a clean single-concern-only review: no - the broader review still leaked through. The lab's "sometimes the broader review is more useful" holds.