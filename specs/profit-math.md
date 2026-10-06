# Deterministic profit math v0.1

Status: authored for private internal testing. No runtime tests were executed in this step.

## Contract

`quote(costs, fee, margin)` returns a `decimal.Decimal` with exponent -2, rounded UP to two decimal places.

`costs` must be a dict containing exactly these seven keys: labor, api_saas, hosting, qa, deployment, maintenance_reserve, risk_contingency. Each value must be a finite, nonnegative decimal string. Missing or unknown keys, malformed values, NaN, Infinity, negative amounts, and non-string cost values raise ValueError. Zero, including signed zero, is accepted.

Fee and margin accept decimal strings, Decimal values, or integers; floats and booleans are rejected to prevent binary floating-point inputs. Both rates must be finite and in [0,1), and their exact sum must be strictly below one. Invalid rates raise ValueError. Rates are fractions: '0.10' means 10%.

## Formula and exact rounding

Let C be the sum of the seven cost amounts, f the fee fraction, and m the target margin fraction.

Q = C / (1 - f - m)

The returned quote is ceil(100 * Q) / 100. Fee and margin are fractions of quoted revenue, not markups on cost. For example, C = 100, f = 0.10, m = 0.20 yields 142.86.

All financial arithmetic uses Decimal. A fresh local context makes the result independent of the caller's precision, rounding mode, and traps. Precision is derived from input magnitudes and exponents to preserve sums, denominator cancellation, quotient digits, and remainder products. Integer-cent division followed by an exact remainder comparison implements upward rounding without first rounding a recurring quotient. The final quantize explicitly uses ROUND_UP. As with any finite runtime, inputs remain subject to Decimal implementation and available memory limits.

## Cost accounting

All seven amounts use one explicit currency and one consistent delivery or maintenance period. The function receives monetary totals; it does not multiply hours by rates, convert currency, infer usage, or add reserves itself.

Assign each underlying expenditure once. If labor already includes QA or deployment hours, allocate those dollars out of labor before putting them in qa or deployment. Do not supply both hours and their dollar conversion as costs. Maintenance reserve and risk contingency must cover distinct documented exposure; do not repeat costs already included in another category. Platform/payment fees represented by fee must not also appear in api_saas or another cost category. This accounting responsibility belongs to normalization; numeric totals alone cannot reveal duplicate expenditures.

## Scenarios and product decisions

Best, Expected, and Downside each require explicit scenario inputs: all seven monetary amounts, fee, margin, currency, period, and evidence for the underlying hours, rates, usage volume, reserves, and contingency. Evaluate each scenario by a separate quote call. Do not invent volume, rates, scenario multipliers, or customer actuals. Do not enforce ordering by changing supplied inputs; unexpected ordering requires review of the assumptions.

Unknown material volume, rates, scope, hosting, or maintenance responsibility produces product decision REVIEW. Unknown is not zero. This uncertainty does not block authoring these internal math rules. The function validates normalized numbers and does not assign PASS, REVIEW, or SKIP or override the existing risk and license rules.

## Benchmark vectors

benchmarks/profit-vectors.json contains complete inputs for every vector. A vector has either expected, a two-decimal string corresponding to the returned Decimal, or error=true, meaning ValueError is expected. Compare both numerical value and exponent -2 for successful cases. These are synthetic mathematical expectations, not executed test results or customer outcomes.
