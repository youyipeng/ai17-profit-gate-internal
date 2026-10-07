# Frozen replacement synthetic blind holdout v0.3

## Authoring boundary and provenance

This replacement set contains 30 fresh, distinct SYNTHETIC scenarios. The author received only the supplied `specs/decision-contract-v03.md` text and the stated authoring step. No product implementation, development fixtures, previous holdout fixtures, predictions, baseline outputs, or evaluation results were supplied or consulted. No external research was used. Amounts, scopes, evidence states, costs, and budgets are stipulated synthetic inputs, not customer actuals, empirical estimates, or retrospective calibration.

Opaque IDs carry no intended label or scope information. Case selection covers contract branches rather than observed model performance. No adaptive resampling, baseline-error targeting, or superiority claim is permitted. Earlier v01 evidence remains retained; retired v0.2 evidence must not be relabeled or substituted into this holdout.

## Artifact envelope

`benchmarks/holdout-v03.json` is a top-level array of exactly 30 objects, each containing only `id`, `brief`, `expected_decision`, and `description`. Complete briefs contain the ten normalized fields: `hard_blockers`, `critical_unknowns`, `risks`, `iru`, `costs`, `fee`, `margin`, `budget`, `reuse_verified`, and `delivery_profile_known`. Case `m8b2q5` deliberately omits `costs` to test missing input and also stipulates an unresolved acceptance criterion.

Each risk dictionary contains exactly auth, license, api, production, sensitive_data, hosting_owner, and maintenance_owner. Risk values are exclusively the case-sensitive values `known`, `unknown`, or `forbidden`. Positive synthetic evidence checks use `known`. Scope, currency, horizon, downside scenario, economic explanations, and oracle reasoning remain outside brief in description. Cost dictionaries, when present, contain exactly the seven required categories as decimal strings. No description may be used to repair, supplement, or reinterpret a candidate input.

## Independent oracle procedure

Labels were assigned directly from the frozen contract, without candidate or baseline predictions:

1. A nonempty explicit hard blocker or any required risk `forbidden` yields SKIP before all other checks.
2. Otherwise missing or malformed input, an unknown risk, nonempty critical_unknowns, IRU at least 9, an unconfirmed delivery profile, fee or margin at least 1, or their sum at least 1 yields REVIEW.
3. Only valid, fully known inputs proceed to economics. Sum every downside cost category, including runtime, custom integration, hosting, maintenance reserve, and contingency.
4. Budget below total cost yields SKIP. Otherwise compute total cost divided by one minus fee minus margin, rounding upward to the next cent. Budget below that adjusted quote yields REVIEW; budget at or above it yields PASS.

Fees and target margins are fractions of revenue, not markups on cost. Reuse does not waive checks or remove custom work or operating costs. Use exact decimal arithmetic; an economic oracle implementation must produce the same result across the registered Decimal contexts rather than inherit ambient rounding or precision accidentally.

## Coverage inventory

The fixed inventory has 6 PASS, 13 REVIEW, and 11 SKIP labels. These counts describe the authored fixtures, not observed product performance.

- Six profitable PASS cases have every required risk `known`, empty blocker and unknown lists, a confirmed delivery profile, and explicit downside costs. They include reusable and fully custom work, low IRU, and four exact-cent quote boundaries.
- Fourteen cases isolate each of the seven required risk dimensions once as `unknown` and once as `forbidden`.
- Three economic SKIP cases cover a one-cent cost deficit, runtime and maintenance costs despite reuse, and substantial custom integration costs despite reuse.
- Three economic REVIEW cases cover a one-cent quote deficit, exact cost coverage without adjusted quote coverage, and runtime and maintenance costs that remain affordable at cost but not at the adjusted quote.
- One irreversible AI case combines an explicit hard blocker with high IRU to exercise precedence.
- One incomplete-input case deliberately omits costs; one case tests IRU exactly 9; one tests an unconfirmed delivery profile.

This inventory does not claim exhaustive malformed-input, fee-domain, or mutation coverage. Registered mathematical and mutation checks remain separate release requirements.

## Seal before evaluation

These returned artifacts are proposed contents. This authoring turn did not write files, compute hashes, execute tests, or observe predictions. The operator must persist the exact accepted artifacts and seal them before either evaluator receives an input.

Before prediction, record SHA-256 digests of the persisted holdout, protocol, and exact frozen contract bytes, together with seal time and artifact versions in a private evaluation manifest. Verify the array length, unique IDs, normalized field boundaries, expected labels against the independent contract oracle, and required coverage before freezing the manifest. Do not represent the seal as completed until those actions have actually occurred.

Preserve the original sealed bytes and digests. Any post-seal edit, label change, or exposure of oracle material invalidates the affected blind evaluation. Do not silently reseal modified cases and retain earlier predictions as blind evidence. Invalid or contaminated evidence must be recorded as such; replacement evidence requires a separately authorized fixed authoring process, never outcome-driven resampling.

## Blind input boundary

After sealing, construct candidate and baseline input projections containing only opaque `id` and the exact `brief`. Exclude expected_decision, description, this protocol, coverage inventory, oracle explanations, label counts, filenames carrying labels, and evaluation summaries. Preserve the deliberate missing field rather than filling defaults.

The candidate is assessed under its intended AI-17 contract. The baseline receives a fixed general-judgment instruction and the same projected cases, without AI-17 rules, quote formulas, thresholds, oracle hints, or labels. Freeze evaluator configurations before prediction. Keep the oracle artifact accessible only to the scoring process and authorized private reviewers. Do not send descriptive narrative to the baseline.

## Evaluation and release boundary

Record actual predictions only after sealing; retain raw outputs and score them against the sealed labels. Record observed agreement, risk misses, output inconsistencies, mutation failures, and registered mathematical failures separately. No prediction or test outcome is asserted by these artifacts.

The frozen release gate still requires at least 30 distinct development cases and at least 10 fresh holdout cases, complete oracle agreement, zero oracle/mutation/output inconsistency failures across every registered math vector and the 3-by-3 Decimal context matrix, zero product risk misses, and strictly fewer product risk misses than baseline risk misses on this same sealed holdout. A baseline with zero misses leaves strict improvement unproven. This 30-case artifact alone does not establish any evaluation or release requirement beyond authored holdout quantity and coverage.

All evidence is synthetic and same-provider. No external client calibration, customer outcome, or superiority is claimed. Invalid, missing, or contaminated evidence blocks release. Public release requires separate explicit authorization; this protocol authorizes only the stated private authoring artifact.
