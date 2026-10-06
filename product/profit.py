import decimal


COST_KEYS = (
    'labor', 'api_saas', 'hosting', 'qa', 'deployment',
    'maintenance_reserve', 'risk_contingency',
)


def _parse(value, name, string_only=False):
    if string_only:
        valid_type = isinstance(value, str)
    else:
        valid_type = isinstance(value, (str, decimal.Decimal, int)) and not isinstance(value, bool)
    if not valid_type:
        raise ValueError(name + ': decimal string required for costs; rates accept strings, Decimal, or integers')
    try:
        result = decimal.Decimal(value)
    except (decimal.DecimalException, ValueError, TypeError):
        raise ValueError(name + ': invalid decimal') from None
    if not result.is_finite() or result < 0:
        raise ValueError(name + ': must be finite and nonnegative')
    return result


def quote(costs, fee, margin):
    """Return the minimum quote, rounded upward to cents, as Decimal."""
    if not isinstance(costs, dict) or set(costs) != set(COST_KEYS):
        raise ValueError('costs must contain exactly the seven required keys')
    amounts = [_parse(costs[key], key, string_only=True) for key in COST_KEYS]
    fee_value = _parse(fee, 'fee')
    margin_value = _parse(margin, 'margin')
    if fee_value >= 1 or margin_value >= 1:
        raise ValueError('fee and margin must each be less than one')

    values = amounts + [fee_value, margin_value]
    # Cover exact aligned sums, cancellation in the denominator, and the
    # integer-cent quotient. Ignore zero exponents: they carry no magnitude.
    nonzero = [value for value in values if value != 0]
    lowest = min([0] + [value.as_tuple().exponent for value in nonzero])
    highest = max([0] + [value.adjusted() for value in nonzero])
    precision = max(28, 2 * (highest - lowest + 1) + 32)
    context = decimal.Context(
        prec=precision,
        rounding=decimal.ROUND_UP,
        Emin=decimal.MIN_EMIN,
        Emax=decimal.MAX_EMAX,
        clamp=0,
    )
    with decimal.localcontext(context):
        denominator = decimal.Decimal('1') - fee_value - margin_value
        if denominator <= 0:
            raise ValueError('fee plus margin must be strictly less than one')
        total = sum(amounts, decimal.Decimal('0'))
        scaled = total * decimal.Decimal('100')
        # Integer division and an exact remainder avoid approximating a
        # recurring quotient before deciding whether another cent is needed.
        cents = scaled // denominator
        if cents * denominator < scaled:
            cents += decimal.Decimal('1')
        return (cents / decimal.Decimal('100')).quantize(
            decimal.Decimal('0.01'), rounding=decimal.ROUND_UP
        )
