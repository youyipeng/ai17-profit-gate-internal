# Local input contract

Top-level object: `currency` (currency code), `cost_horizon` (explicit period), `brief`, optional `tasks` and `build_factor`, optional `scenarios`.

`brief` keys: `hard_blockers` (list), `critical_unknowns` (list), `risks` (exact keys auth,license,api,production,sensitive_data,hosting_owner,maintenance_owner; each known/unknown/forbidden), `iru` (nonnegative evidenced number or null), `costs` (exact keys labor,api_saas,hosting,qa,deployment,maintenance_reserve,risk_contingency; decimal strings or null), `fee`,`margin`,`budget` (decimal strings or null), `reuse_verified`,`delivery_profile_known` (booleans). Costs represent downside over the declared horizon. Missing/invalid required input yields REVIEW with no exact quote.

Each task has category,optimistic,most_likely,pessimistic; hour values are decimal strings, all eight categories required. build_factor is a decimal string in (0,1], evidence required; it scales build only. Missing tasks mean delivery estimates are unavailable, not zero.

Optional scenarios: best/expected/downside, each with a complete seven-category `costs` object and optional `quote` decimal string. Required scenario inputs include explicit fee and margin in brief. Scenario results are withheld unless the core decision allows a quote. Example data is synthetic, not calibrated client truth.
