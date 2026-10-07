import decimal


RISK_KEYS = (
    'auth', 'license', 'api', 'production', 'sensitive_data',
    'hosting_owner', 'maintenance_owner',
)
COST_KEYS = (
    'labor', 'api_saas', 'hosting', 'qa', 'deployment',
    'maintenance_reserve', 'risk_contingency',
)
REQUIRED = (
    'hard_blockers', 'critical_unknowns', 'risks', 'iru', 'costs',
    'fee', 'margin', 'budget', 'reuse_verified', 'delivery_profile_known',
)


def _result(decision, reasons):
    return {
        'decision': decision,
        'reasons': reasons,
        'quote_allowed': decision == 'PASS',
    }


def _money(value):
    if not isinstance(value, str) or not value.strip():
        raise ValueError('finite nonnegative decimal string required')
    try:
        number = decimal.Decimal(value)
    except (decimal.DecimalException, ValueError, TypeError):
        raise ValueError('invalid decimal string') from None
    if not number.is_finite() or number < 0:
        raise ValueError('finite nonnegative decimal string required')
    return number


def _context(values):
    nonzero = [value for value in values if value != 0]
    lowest = min([0] + [value.as_tuple().exponent for value in nonzero])
    highest = max([0] + [value.adjusted() for value in nonzero])
    return decimal.Context(
        prec=max(28, 2 * (highest - lowest + 1) + 32),
        rounding=decimal.ROUND_HALF_EVEN,
        Emin=decimal.MIN_EMIN, Emax=decimal.MAX_EMAX, clamp=0,
    )


def decide(brief):
    """Decide a normalized brief without quoting, I/O, or input mutation."""
    if not isinstance(brief, dict):
        return _result('REVIEW', ['brief: dictionary required'])

    # Evidenced hard blockers take precedence even over malformed inputs.
    skips = []
    blockers = brief.get('hard_blockers')
    if isinstance(blockers, list) and blockers:
        skips.append('hard_blockers: nonempty')
    risks = brief.get('risks')
    if isinstance(risks, dict):
        for key in RISK_KEYS:
            if risks.get(key) == 'forbidden':
                skips.append('risks.' + key + ': forbidden')
    if skips:
        return _result('SKIP', skips)

    reasons = []
    for key in REQUIRED:
        if key not in brief:
            reasons.append(key + ': missing')

    for key in ('hard_blockers', 'critical_unknowns'):
        if key in brief:
            value = brief[key]
            if not isinstance(value, list):
                reasons.append(key + ': list required')
            elif key == 'critical_unknowns' and value:
                reasons.append('critical_unknowns: nonempty')

    if not isinstance(risks, dict):
        reasons.append('risks: dictionary required')
    else:
        for key in RISK_KEYS:
            value = risks.get(key)
            if value != 'known':
                reasons.append('risks.' + key + ': missing, unknown, or invalid')
        if set(risks) != set(RISK_KEYS):
            reasons.append('risks: exactly seven required keys expected')

    if 'iru' in brief:
        value = brief['iru']
        if isinstance(value, bool) or not isinstance(value, (int, float, decimal.Decimal)):
            reasons.append('iru: finite nonnegative number required')
        else:
            try:
                iru = decimal.Decimal(str(value))
                if not iru.is_finite() or iru < 0:
                    reasons.append('iru: finite nonnegative number required')
                elif iru >= 9:
                    reasons.append('iru: at least 9')
            except (decimal.DecimalException, ValueError, TypeError):
                reasons.append('iru: invalid number')

    for key in ('reuse_verified', 'delivery_profile_known'):
        if key in brief and not isinstance(brief[key], bool):
            reasons.append(key + ': boolean required')
    if brief.get('delivery_profile_known') is not True:
        reasons.append('delivery_profile_known: not confirmed')

    amounts = []
    costs = brief.get('costs')
    if not isinstance(costs, dict) or set(costs) != set(COST_KEYS):
        reasons.append('costs: exactly seven downside cost keys required')
    else:
        for key in COST_KEYS:
            try:
                amounts.append(_money(costs[key]))
            except ValueError:
                reasons.append('costs.' + key + ': invalid or missing money')

    money = {}
    for key in ('fee', 'margin', 'budget'):
        try:
            money[key] = _money(brief.get(key))
        except ValueError:
            reasons.append(key + ': invalid or missing money')

    if 'fee' in money and 'margin' in money:
        try:
            with decimal.localcontext(_context(list(money.values()) + amounts)):
                if money['fee'] >= 1 or money['margin'] >= 1:
                    reasons.append('fee and margin: each must be less than one')
                elif money['fee'] + money['margin'] >= 1:
                    reasons.append('fee plus margin: must be less than one')
        except (decimal.DecimalException, ValueError, OverflowError):
            reasons.append('money: arithmetic capacity exceeded')

    # Economics is assessed only when the whole brief is known and valid.
    if reasons:
        return _result('REVIEW', reasons)
    try:
        with decimal.localcontext(_context(amounts + list(money.values()))):
            downside = sum(amounts, decimal.Decimal('0'))
            if money['budget'] < downside:
                return _result('SKIP', ['budget: below total downside costs'])
            denominator = decimal.Decimal('1') - money['fee'] - money['margin']
            scaled = downside * decimal.Decimal('100')
            cents = scaled // denominator
            if cents * denominator < scaled:
                cents += decimal.Decimal('1')
            minimum_quote = cents / decimal.Decimal('100')
            if money['budget'] < minimum_quote:
                return _result('REVIEW', ['budget: below fee and margin adjusted minimum quote'])
    except (decimal.DecimalException, ValueError, OverflowError):
        return _result('REVIEW', ['money: arithmetic capacity exceeded'])
    return _result('PASS', ['complete known brief; budget covers fee and margin adjusted quote'])
