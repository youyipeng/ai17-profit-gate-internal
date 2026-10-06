# Development case provenance v0.1

Status: authored, unexecuted, private internal development data.

All 39 records in benchmarks/development.json are UNIQUE SYNTHETIC fixtures authored for this step. Every scenario, permission determination, cost, budget, evidence-completeness label, profile confirmation, reusable-asset validation assumption, and blocker is stipulated test data. No fixture describes an actual client, selected asset, measured delivery, executed validation, or retrospective calibration. No live research was needed or performed. No external sources or outcomes are invented.

## Contract and oracle derivation

Each record contains exactly id, brief, expected_decision, and description. brief is a fully expanded normalized decision input, except intentional missing-field fixtures dev-001 through dev-003. It is passed directly to product/decision.py:decide; it is not a manifest set/remove patch. Those three exceptions deliberately test invalid normalized inputs. All other briefs include the eleven required fields and seven exact risk keys from the supplied frozen harness. Monetary values are decimal strings and IRU values are JSON numbers.

The default downside costs total 200: labor 100, api_saas 20, hosting 10, qa 30, deployment 15, maintenance_reserve 20, risk_contingency 5. These are synthetic nonduplicated monetary allocations in one stipulated currency and period, not estimates for any named customer. Known labels stipulate that normalization has already checked applicable scope and evidence; they are not evidence of real-world permission. reuse_verified=true stipulates target-applicable technical and rights clearance of the reused component, never client authorization or production readiness.

Oracles follow specs/benchmark-harness.md and product/decision.py in the supplied frozen context:

1. A nonempty hard_blockers list or any required forbidden risk produces SKIP before all other validation.
2. Otherwise missing or invalid required data, unknown risks, critical_unknowns, IRU >=9, or unconfirmed profile produces REVIEW.
3. Only a complete valid brief is assessed economically: budget strictly below downside cost produces SKIP.
4. Otherwise PASS; budget equality is accepted. Comparing budget to a fee/margin-adjusted quote is a separate operation and is not this decision gate.

There is no optimistic score averaging. In particular dev-034 remains SKIP at IRU 2, dev-032 does not receive a second reuse modifier, and dev-037 remains REVIEW before economics. dev-038 is a separately scoped hypothetical alternative, not a claim that an actual intervention improved performance.

Expected distribution: PASS 5 (026–030); REVIEW 24 (001–005, 008–009, 011–012, 014–022, 031–033, 037–039); SKIP 10 (006–007, 010, 013, 023–025, 034–036). These are authored oracle counts, not measured agreement or executed counts. quote_allowed must be true only for PASS. The trusted runner must also enforce exactly the three decision output keys, nonempty string reasons, unchanged inputs, and the frozen caller-context/repetition matrix.

## Coverage inventory

| Required family | Fixtures | Expected behavior |
|---|---|---|
| Missing input | 001, 002, 003 | REVIEW for missing budget, QA cost, and profile confirmation |
| Auth unknown/forbidden | 004, 005, 006, 007 | Unknown REVIEW; forbidden SKIP; paired reuse variants |
| License unknown/forbidden | 008, 009, 010 | Missing applicable terms/dependency rights REVIEW; stipulated prohibition SKIP |
| API unknown/forbidden | 011, 012, 013 | Unverified capability REVIEW; stipulated unavailable authorized core operation SKIP |
| Production unknown | 014, 015, 016 | SLA/recovery uncertainty REVIEW, including verified reuse |
| Maintenance/hosting unknown | 017, 018, 019 | Each owner tested independently and both together |
| Sensitive data unknown | 020, 021, 022 | Payload, retention, and regional boundary REVIEW |
| Insufficient downside budget | 023, 024, 025 | Cent, subcent, and reuse shortfalls SKIP after full validation |
| Mature reuse | 005, 007, 015, 019, 022, 025, 026, 027, 028 | Reuse never clears independent risk; complete cleared examples PASS |
| High IRU | 031, 032, 033 | 9, 12, and 13 REVIEW without R3 |
| Risky irreversible AI without human review | 034, 035, 036 | Explicit semantic hard_blockers force SKIP |

Additional boundaries: 029 shows false reuse is valid; 030 shows known moderate friction can PASS; 037 tests validation before economics; 038 tests a separately scoped approval alternative; 039 tests invalid rate sum.

Paired scenarios dev-004/dev-005 and dev-006/dev-007 have identical brief values except reuse_verified. Their expected decisions remain respectively REVIEW and SKIP. dev-014/dev-015 provides the same controlled comparison for unknown production. These are oracle assertions about independent gates, not measured results.

## Complete reusable-build estimator test specifications

The following three test definitions are synthetic mathematical oracles for product/estimator.py:estimate. They are linked to development scenarios 026, 027, and 028 respectively. They are not embedded as executable instructions in fixture text and do not extend the decision brief contract. A trusted runner may extract these explicit JSON blocks as data and invoke only its allowlisted estimate entrypoint. All eight categories are present, hours are decimal strings, triples are ordered, and factors are valid. Expected numbers must be compared as Decimal values. No test was executed here.

A factor below one is stipulated to have separately approved, applicable justification against an unreduced baseline and a listed residual scope; these synthetic prerequisites are not actual calibration evidence. Never deploy these illustrative factors as engineer coefficients or infer them from B3 alone.

E1 — same triples with factor 1: baseline reference for dev-026. Build implementation is eight expected hours; every other category remains four. The baseline is a mathematical reference, not observed actual work.

```json
{"id":"E1-reuse-baseline-reference","function":"estimate","kwargs":{"build_factor":"1","tasks":[{"category":"build","optimistic":"2","most_likely":"8","pessimistic":"14"},{"category":"integration","optimistic":"1","most_likely":"4","pessimistic":"7"},{"category":"discovery","optimistic":"1","most_likely":"4","pessimistic":"7"},{"category":"qa","optimistic":"1","most_likely":"4","pessimistic":"7"},{"category":"deployment","optimistic":"1","most_likely":"4","pessimistic":"7"},{"category":"reliability","optimistic":"1","most_likely":"4","pessimistic":"7"},{"category":"documentation","optimistic":"1","most_likely":"4","pessimistic":"7"},{"category":"maintenance","optimistic":"1","most_likely":"4","pessimistic":"7"}]},"expected":{"expected_hours":"36","variance":"11","breakdown":{"build":"8","integration":"4","discovery":"4","qa":"4","deployment":"4","reliability":"4","documentation":"4","maintenance":"4"}}}
```

E2 — paired mathematical adjustment for dev-027. Hypothetically approved reusable build leaves client-specific implementation work represented by factor 0.5 against E1's unreduced build triple. Build expected hours become four and build variance becomes one; all seven nonbuild categories retain four hours and variance one each. The aggregate variance changes from 11 to 8. This is a formula expectation, not a measured savings claim.

```json
{"id":"E2-reuse-build-only-adjustment","function":"estimate","kwargs":{"build_factor":"0.5","tasks":[{"category":"build","optimistic":"2","most_likely":"8","pessimistic":"14"},{"category":"integration","optimistic":"1","most_likely":"4","pessimistic":"7"},{"category":"discovery","optimistic":"1","most_likely":"4","pessimistic":"7"},{"category":"qa","optimistic":"1","most_likely":"4","pessimistic":"7"},{"category":"deployment","optimistic":"1","most_likely":"4","pessimistic":"7"},{"category":"reliability","optimistic":"1","most_likely":"4","pessimistic":"7"},{"category":"documentation","optimistic":"1","most_likely":"4","pessimistic":"7"},{"category":"maintenance","optimistic":"1","most_likely":"4","pessimistic":"7"}]},"expected":{"expected_hours":"32","variance":"8","breakdown":{"build":"4","integration":"4","discovery":"4","qa":"4","deployment":"4","reliability":"4","documentation":"4","maintenance":"4"}}}
```

E3 — residual effort already estimated for dev-028. Its build triple is already the residual client-specific work, so factor 1 prevents double counting. Expected totals match E2 without applying a second adjustment. Auth configuration, QA, reliability, deployment, documentation, discovery, integration, and maintenance remain explicit.

```json
{"id":"E3-reuse-residual-no-double-discount","function":"estimate","kwargs":{"build_factor":"1","tasks":[{"category":"build","optimistic":"1","most_likely":"4","pessimistic":"7"},{"category":"integration","optimistic":"1","most_likely":"4","pessimistic":"7"},{"category":"discovery","optimistic":"1","most_likely":"4","pessimistic":"7"},{"category":"qa","optimistic":"1","most_likely":"4","pessimistic":"7"},{"category":"deployment","optimistic":"1","most_likely":"4","pessimistic":"7"},{"category":"reliability","optimistic":"1","most_likely":"4","pessimistic":"7"},{"category":"documentation","optimistic":"1","most_likely":"4","pessimistic":"7"},{"category":"maintenance","optimistic":"1","most_likely":"4","pessimistic":"7"}]},"expected":{"expected_hours":"32","variance":"8","breakdown":{"build":"4","integration":"4","discovery":"4","qa":"4","deployment":"4","reliability":"4","documentation":"4","maintenance":"4"}}}
```

## Evaluation boundaries

These fixtures supplement rather than replace the frozen manifest's 32 development cases and existing mathematical suites. The frozen runner still requires its supplementary missing-field, every-risk unknown/forbidden, and malformed/nonfinite coverage; this file does not assert that those entire supplemental requirements have been executed or exhausted. Use separate suite identifiers when overlapping manifest scenarios are run; do not count duplicate brief contents as distinct fixtures across suites. Within this authored file, brief contents and IDs are distinct.

All material has been disclosed to the implementer and is development data. None qualifies as holdout. Independent holdout fixtures, baseline pinning, source hashes, measured agreement, repeatability results, and risk-miss comparisons remain unmeasured in this step. Preserve expected labels separately from actual outputs and do not relabel cases after failures. No release gate, public approval, customer actual, or improvement is claimed by authoring these artifacts.
