# PERT estimator and Delivery Profile v0.1

Status: authored for private internal testing. Benchmark values are synthetic mathematical expectations. No runtime tests were executed in this step.

## Numeric contract

`pert(O, M, P)` returns a dict with Decimal `expected` and `variance`:

- expected = (O + 4M + P) / 6, in hours.
- variance = ((P - O) / 6)^2, in squared hours.

Inputs accept decimal strings, Decimal values, or integers. Floats, booleans, malformed decimals, nonfinite numbers, negatives, and unordered triples raise ValueError. O <= M <= P is required; equal values and signed zero are accepted.

`estimate(tasks, build_factor)` requires a nonempty list of task dicts. Each dict has exactly category, optimistic, most_likely, pessimistic. Task hours must be decimal strings. Category names are case-sensitive and exactly: build, integration, discovery, qa, deployment, reliability, documentation, maintenance. Every category must appear at least once; repeated categories are summed. Missing categories, empty or unknown categories, missing or extra keys, malformed tasks, and invalid triples raise ValueError. A zero triple represents an explicitly assessed zero-hour category, never an unknown.

The finite build_factor accepts the same types as pert inputs and must be in (0,1]. Each build task's expected hours is multiplied by build_factor and its variance by build_factor squared. No other category is scaled. The return dict contains Decimal expected_hours, Decimal variance, and breakdown mapping all eight categories to Decimal expected hours. The function neither infers factors nor assigns product decisions.

A fresh local Decimal context uses ROUND_HALF_EVEN and input-derived precision of at least 50 significant digits. The caller's precision, rounding, and traps do not control arithmetic. Recurring decimal results are finite approximations; no hour or currency quantization occurs. Input magnitude, task count, and available memory remain subject to Decimal implementation limits. Aggregate variance sums task variances under an independence assumption; correlated tasks require separate documented scenario analysis. The returned variance is not a confidence interval, delivery guarantee, or elapsed calendar duration.

## Delivery Profile

Use the frozen delivery_profile fields: engineer_experience, stack_familiarity, ai_assistance, reusable_internal_assets. Record their values, evidence references, profile version, scope, target stack/version, operating environment, and maintenance period. These labels describe conditions; they are not engineer speed coefficients. Do not assign invented multipliers to beginner/intermediate/advanced, low/medium/high familiarity, AI assistance, or asset availability.

Before quoting, establish task triples for the actual delivery profile and residual scope. Unknown or unsupported material profile values require product decision REVIEW before quoting. An internal exploratory calculation may be retained with its assumptions, but must not be presented as a cleared quote. Missing profile evidence is an ordinary product uncertainty, not a blocker to authoring these rules.

Calibration requires authorized, observed delivery records: original task estimates, category allocations, actual hours, work boundaries, delivery_profile values, stack/version, reuse evidence, interruptions, rework, and maintenance window. Record sample size, exclusions, and uncertainty. Separate productive labor from elapsed waiting time. Avoid treating a changed scope as a speed improvement. Compare like-for-like categories and profiles, assess held-out predictive error and systematic underestimation, and version the calibration only after evidence review. No customer actuals, improvement percentages, or engineer coefficients are asserted here.

build_factor is a separately justified build-only adjustment against the same documented baseline. Use 1 when no reduction is approved. A factor below 1 requires applicable reuse rights, relevant validation, measured or otherwise approved calibration evidence, and a listed residual build scope. Reuse bands alone do not establish numerical savings. If task triples already describe the reduced residual build effort, use factor 1 to avoid counting savings twice. A required increase in effort belongs in task triples; this factor cannot exceed 1. Unknown applicability or an unsupported requested reduction requires REVIEW.

## IRU friction and production overhead

Apply the frozen IRU rubric to identify integration friction and decision gates. IRU is an ordinal risk measure, not an hours conversion table. Do not multiply an IRU score or tier by invented engineer hours. Map evidenced friction to explicit tasks and justified O/M/P ranges: auth configuration and approval handling, connector capability checks, schema mapping, pagination, quotas, state synchronization, retries, and recovery. List unresolved feasibility separately. Count each root cause once and apply project modifiers once. The verified template modifier -1 cannot cancel an R3 blocker or create effort credit by itself.

Production delivery includes discovery and scope validation; integration setup; QA and failure-path validation; deployment environments and authorized configuration; reliability work such as idempotency, monitoring, alerting, backup and recovery; documentation and handoff; and maintenance over an explicit period. Build reduction leaves all these categories intact. Use scoped zero tasks only with evidence that no work is required. Distinguish QA validation from reliability implementation and initial deployment from ongoing maintenance to avoid duplication. External approvals may affect elapsed schedule even when labor is small.

24x7, SLA, volume, sensitive-data boundaries, hosting ownership, and maintenance ownership must be evidenced before a quote. Material unknowns require REVIEW; explicit R3 conditions retain SKIP precedence. PERT cannot override license, permission, reliability, scope, or commercial gates. Pass category hours into cost normalization with evidenced rates, currency, and period; do not count QA/deployment labor both inside labor and again as separate costs in profit.py.

## Benchmark interpretation

benchmarks/pert-vectors.json is an array. Each vector names function and complete kwargs. Success cases contain expected decimal strings, including a complete breakdown for estimate. Compare Decimal values rather than textual trailing zeros; all returned numeric values must be Decimal. Error cases require ValueError. For vectors with comparison='absolute_tolerance', compare each numeric result to its expected string within the specified tolerance. These tolerances check recurring arithmetic without asserting exact rational representation. No vector represents an executed outcome or measured delivery performance.
