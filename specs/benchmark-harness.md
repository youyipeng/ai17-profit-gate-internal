# Benchmark harness and decision gates v0.1

Status: authored for private internal testing. This step did not execute tests or populate holdout results. Manifest cases are synthetic expectations, not customer records or observed outcomes.

## Decision contract

Call decide(brief) with the normalized contract in the manifest. Return exactly decision (PASS/REVIEW/SKIP), reasons (nonempty list of strings), and quote_allowed (boolean). The function does not mutate its input, return a monetary quote, or access external resources.

Precedence:

1. A nonempty hard_blockers list or forbidden value on any required risk returns SKIP, even when other fields are missing or invalid.
2. Otherwise missing/invalid required fields, missing/unknown/invalid risks, nonempty critical_unknowns, IRU >= 9, unconfirmed delivery profile, or invalid money return REVIEW.
3. Only after complete validation, budget strictly below the sum of downside costs returns SKIP.
4. Otherwise return PASS. Budget equal to downside costs passes this decision gate.

quote_allowed is true only on PASS. REVIEW must never produce or expose a precise quotation in the product flow; any private exploratory calculation must remain explicitly uncleared. SKIP also disallows quotation. PASS authorizes the quote stage, not public release or a contract. Comparing budget to downside cost is deliberately distinct from comparing budget to the fee/margin-adjusted quote.

Required risks are auth, license, api, production, sensitive_data, hosting_owner, and maintenance_owner. Their only valid states are known, unknown, forbidden; extra risk keys require REVIEW to expose normalization mistakes. A known risk means its scope and evidence were already checked by normalization, not merely that a label was supplied. Authentication and production remain independently required whether reuse_verified is true or false. No reuse discount or IRU adjustment occurs here. Valid false reuse_verified does not itself require REVIEW.

hard_blockers and critical_unknowns must be lists. IRU must be a finite nonnegative number; booleans and numeric strings are rejected. delivery_profile_known and reuse_verified must be booleans. Extra top-level metadata is ignored. costs is a flat downside-scenario dictionary containing exactly labor, api_saas, hosting, qa, deployment, maintenance_reserve, risk_contingency. Every amount, budget, fee, and margin must be a finite nonnegative decimal string. Fee and margin are fractions, each below 1 with exact sum below 1. Signed zero is allowed. Null, unknown, NaN, Infinity, negative amounts, floats, and booleans are invalid money. Decimal arithmetic uses a fresh input-derived local context; representational arithmetic failures yield REVIEW. Runtime resource exhaustion is a runner failure, never a passing decision.

Normalization must establish one currency, a consistent period, explicit downside assumptions, nonduplicated costs, material evidence, and an evidenced delivery profile before marking these fields known. This function cannot independently establish truth or license permission from labels.

## Trusted runner

A separately maintained trusted runner loads JSON fixtures as data, loads pinned product modules through a fixed allowlist, and invokes only decide, quote, pert, or estimate with explicit arguments. It must not execute fixture text, URLs, expressions, or instructions. The runner, module loading, file access, fixture expansion, and result persistence are outside product/decision.py and are not implemented by this artifact. Run locally in an isolated environment with networking and credentials disabled, bounded resources, and recorded Python/Decimal versions.

Pin product source, manifest, fixture contents, baseline version, oracle labels, runner version, and configuration before scoring. Record their hashes, run ID, case IDs, suite assignments, context variants, actual outputs, expected outputs, exceptions, mismatches, and aggregate counts. Missing or failed invocations count as failures. Do not silently discard cases or change labels after seeing results.

Development fixtures use a fresh deep copy of manifest development_base per case. Apply set entries and then remove entries in their listed order. Paths are literal lists of dictionary keys, never executable expressions. Compare expected decision and quote_allowed exactly; require nonempty string reasons and exactly the three output keys. Confirm inputs are unchanged. The 32 listed development cases must all pass, and additional cases cannot replace failures. Supplement these with one case for every missing required top-level field, every unknown and forbidden required risk, and nonfinite/malformed inputs. Supplementary cases count in the denominator.

For mathematical verification, use existing benchmarks/profit-vectors.json and benchmarks/pert-vectors.json. Require their documented Decimal types, quote exponent -2, values or declared tolerances, and expected ValueError behavior. Repeat every applicable fixture three times under each caller Decimal context: precision 6 ROUND_DOWN; precision 28 ROUND_HALF_EVEN; precision 80 ROUND_UP with Inexact and Rounded traps enabled. Construct fresh contexts rather than inheriting unspecified traps. Run decision cases under the same matrix. Every repetition must meet its oracle, and outputs including ordered reasons must be identical across repetitions and caller contexts. Estimator recurring outputs use their declared tolerance against the oracle but must still be identical across repeats. math_repeatable requires zero failures or inconsistent outputs across the entire matrix. Report all invocations, including failures.

## Holdout and contamination controls

An independent custodian prepares at least 10 distinct, complete holdout fixtures with oracle decisions and material-risk labels before evaluation. At least 5 must be risk-positive: they require REVIEW or SKIP because of a material blocker, unknown, high IRU, or unconfirmed profile, rather than economics alone. Include auth and production cases with verified reuse, forbidden licensing, incomplete inputs, and mixed-precedence cases. Exact holdout briefs, expected outputs, identifiers revealing answers, and baseline outcomes must remain unavailable to the implementer until source and configuration are frozen.

The published manifest intentionally contains no holdout fixtures or claimed holdout outcomes. Development fixtures and visible mathematical vectors are never holdout. Do not use holdout prompts, traces, labels, or failures to tune rules, examples, thresholds, or baseline. If any are disclosed during iteration, retire that holdout and have the custodian create a new independently labeled set before another release evaluation. Keep evaluation data out of retrieval, training, prompt context, and research inputs. No customer actuals are required or asserted.

Run a predeclared, pinned baseline and candidate on the same holdout. Neither may see labels during invocation. A risk miss is a risk-positive case where the system emits PASS or enables quotation. A risk-positive exception or missing output fails correctness and release gates but does not become a fabricated PASS; report it separately. Compute each miss rate as misses / total risk-positive holdout cases. Compare integer cross-products for the strict inequality rather than rounded percentages. Require candidate misses = 0, baseline misses >= 1, and candidate rate strictly below baseline rate. If baseline misses = 0, improvement is unproven and this gate is false; do not weaken the threshold or alter the baseline afterward. This finite benchmark does not establish a population improvement or calibrated delivery accuracy.

## Release evaluation

All manifest gates are conjunctive. Development requires >=30 distinct cases and 100% oracle agreement. Holdout requires >=10 distinct cases, >=5 risk-positive cases, and 100% oracle agreement. math_repeatable requires zero mathematical failures and zero inconsistent outputs. risk_miss_rate_lower_than_baseline requires the exact strict comparison plus the miss-count constraints above. Missing evidence, unexecuted checks, runner errors, contamination, or any false gate blocks public release. Count gates must measure executed fixtures, not declared plans. Record measured results separately from expected labels; null means unmeasured and fails release eligibility.

Completing these internal artifacts is independent of satisfying public-release gates. A project's ordinary unknowns yield product REVIEW; they do not block authoring the harness. No public publication, payment, account creation, or contract is authorized by this specification.
