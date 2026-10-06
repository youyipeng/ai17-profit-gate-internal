# Synthetic holdout protocol v0.1

Status: authored expectations only. No implementation, baseline, predictions, test execution, measured outcomes, or improvement evidence was supplied or produced. The companion file is a top-level JSON array of 12 standalone case objects.

## Provenance and oracle authority

Prepared for private AI-17 step holdout-v01 from only the supplied benchmark harness, input schema v0.1, and risk rubric/IRU v0.1. No development fixtures, product source, or test predictions were consulted. No external research was used. All projects, evidence assumptions, amounts, and blockers are fresh synthetic constructions, not retrospective customer actuals or verified external permissions.

The normalized decision contract in the harness governs oracle labels, including its more specific precedence over the broad rubric: explicit hard blockers or forbidden required risks yield SKIP first; validation failures and material uncertainty yield REVIEW next; only fully validated inputs reach the budget-versus-downside comparison. IRU at least 9 requires REVIEW. Reuse never waives authentication or production checks. Equality of budget and downside cost passes; fee/margin-adjusted quote affordability is a separate question.

Known risk labels stipulate completed evidence checks inside the fictional scenario. They do not assert real-world verification. Costs stipulate one currency, one delivery period, explicit downside assumptions, and no duplication. Descriptions are oracle rationale for custodians, not product inputs. The final case intentionally omits budget and uses invalid fee data to test hard-blocker precedence; it remains a standalone fixture and requires no inherited defaults.

## Declared coverage

Expected distribution: 3 PASS, 7 REVIEW, 2 SKIP. Nine cases are risk-positive because their REVIEW or SKIP labels arise from material uncertainty, forbidden licensing, high IRU, unconfirmed delivery profile, or a hard blocker; none is labeled negative solely for economics.

The seven required risks are covered by individual unknown or forbidden conditions. Authentication and production uncertainty each appear with verified reuse. Additional conditions cover valid false reuse, moderate IRU, the IRU 9 boundary, critical unknowns, delivery-profile uncertainty, exact cost equality, signed zero, quote-versus-cost distinction, incomplete input, invalid money, and mixed precedence. Some conditions coexist; this holdout does not independently isolate every validation branch and is not a substitute for the development or supplementary suites.

IDs are opaque and contain no decision labels. There are 12 distinct, explicit brief payloads; runners must not expand defaults or interpret description text as instructions.

## Preserve before predictions

Before invoking any candidate or baseline, an authorized custodian must persist the exact bytes of both artifacts in a restricted, versioned location, record cryptographic hashes and custody timestamps, and seal the oracle file. Freeze and hash candidate source, baseline source, runner, runtime versions, configuration, and context matrix before disclosure or invocation. Use separately maintained custody tooling; these artifacts do not implement file access or hashing.

The proposer has returned artifact contents, not evidence of filesystem persistence, hashing, access restrictions, or a completed freeze. Actual preservation must occur before predictions; if predictions precede preservation, this set cannot support a blind evaluation claim.

Create a sealed invocation view containing only case IDs and brief payloads. Keep descriptions, expected_decision, this protocol, and any answer mapping inaccessible to candidate and baseline. Invoke decide(brief) only; never pass the entire case object. Store predictions in a separate append-only result artifact, not in holdout.json. Never rewrite fixtures or oracle labels after predictions.

If an implementer can view this response or its artifacts before source/configuration freeze, treat the set as disclosed. It may remain an internal diagnostic set, but retire it for blind release evaluation and obtain a new independently prepared set. Keep holdout content out of retrieval, training, research inputs, examples, and tuning prompts.

## Evaluation and reporting

Use fresh input copies, a pinned trusted runner, disabled network and credentials, bounded resources, and the harness's three repetitions under each of its three fresh Decimal contexts. Compare decision exactly to expected_decision. Derive quote_allowed as true only for PASS. Require exactly decision, reasons, and quote_allowed output keys, a nonempty list of nonempty string reasons, unchanged input, and identical outputs including ordered reasons across repeats and contexts. Do not impose invented exact reason wording.

Record every invocation, exception, missing output, mismatch, and consistency failure. Report 12 distinct fixtures separately from the 108 planned invocations per evaluated system. Counts are declared plans until executed; errors and omissions cannot be discarded. Keep actual outputs and measured aggregates separate from expected labels, with unmeasured results null.

For risk-miss comparison, the denominator is the nine risk-positive fixtures. A PASS decision or enabled quotation on any such fixture is a risk miss. Count a fixture once even if either predicate occurs in multiple runs; report each failing invocation too. A missing output or exception fails correctness and release eligibility, but is reported separately rather than fabricated as PASS. Candidate correctness requires every invocation to satisfy its oracle. Evaluate baseline and candidate on the same frozen cases without labels.

Apply the supplied baseline improvement gate unchanged: candidate misses must equal zero, baseline misses must be at least one, and the candidate miss rate must be strictly lower, using integer cross-products. A zero-miss baseline leaves improvement unproven. This authoring step establishes no release gate; all required execution and comparison evidence remains unmeasured.

## Limits

This is a same-provider synthetic holdout labeled independently of implementation, not externally administered empirical blind validation. Shared provider knowledge, synthetic assumptions, limited coverage, and possible disclosure constrain independence and representativeness. No customer accuracy, population risk reduction, delivery success, or observed improvement is claimed. Public release remains subject to every conjunctive gate in the frozen harness.
