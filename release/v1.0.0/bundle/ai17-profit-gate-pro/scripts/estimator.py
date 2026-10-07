import decimal


CATEGORIES = (
    'build', 'integration', 'discovery', 'qa', 'deployment',
    'reliability', 'documentation', 'maintenance',
)
TASK_KEYS = ('category', 'optimistic', 'most_likely', 'pessimistic')


def _parse(value, name, string_only=False):
    if string_only:
        valid = isinstance(value, str)
    else:
        valid = isinstance(value, (str, decimal.Decimal, int)) and not isinstance(value, bool)
    if not valid:
        raise ValueError(name + ': decimal string required for task hours; other numbers accept strings, Decimal, or integers')
    try:
        number = decimal.Decimal(value)
    except (decimal.DecimalException, ValueError, TypeError):
        raise ValueError(name + ': invalid decimal') from None
    if not number.is_finite() or number < 0:
        raise ValueError(name + ': must be finite and nonnegative')
    return number


def _triple(optimistic, most_likely, pessimistic, string_only=False):
    values = (
        _parse(optimistic, 'optimistic', string_only),
        _parse(most_likely, 'most_likely', string_only),
        _parse(pessimistic, 'pessimistic', string_only),
    )
    if not values[0] <= values[1] <= values[2]:
        raise ValueError('hours must satisfy optimistic <= most_likely <= pessimistic')
    return values


def _context(values, count=1):
    nonzero = [value for value in values if value != 0]
    lowest = min([0] + [value.as_tuple().exponent for value in nonzero])
    highest = max([0] + [value.adjusted() for value in nonzero])
    precision = max(50, 4 * (highest - lowest + 1) + len(str(count)) + 20)
    return decimal.Context(
        prec=precision, rounding=decimal.ROUND_HALF_EVEN,
        Emin=decimal.MIN_EMIN, Emax=decimal.MAX_EMAX, clamp=0,
    )


def _calculate(values):
    optimistic, most_likely, pessimistic = values
    six = decimal.Decimal('6')
    expected = (optimistic + decimal.Decimal('4') * most_likely + pessimistic) / six
    spread = (pessimistic - optimistic) / six
    return expected, spread * spread


def pert(optimistic, most_likely, pessimistic):
    """Return Decimal expected hours and variance in squared hours."""
    values = _triple(optimistic, most_likely, pessimistic)
    with decimal.localcontext(_context(values)):
        expected, variance = _calculate(values)
        return {'expected': expected, 'variance': variance}


def estimate(tasks, build_factor):
    """Aggregate complete category coverage; scale only build work."""
    if not isinstance(tasks, list) or not tasks:
        raise ValueError('tasks must be a nonempty list')
    factor = _parse(build_factor, 'build_factor')
    if factor <= 0 or factor > 1:
        raise ValueError('build_factor must be in (0, 1]')
    parsed = []
    present = set()
    values = [factor]
    for task in tasks:
        if not isinstance(task, dict) or set(task) != set(TASK_KEYS):
            raise ValueError('each task must contain exactly category, optimistic, most_likely, pessimistic')
        category = task['category']
        if not isinstance(category, str) or category not in CATEGORIES:
            raise ValueError('unknown or empty category')
        triple = _triple(task['optimistic'], task['most_likely'], task['pessimistic'], string_only=True)
        parsed.append((category, triple))
        present.add(category)
        values.extend(triple)
    if present != set(CATEGORIES):
        raise ValueError('all eight categories must appear')
    with decimal.localcontext(_context(values, len(tasks))):
        breakdown = {category: decimal.Decimal('0') for category in CATEGORIES}
        variance = decimal.Decimal('0')
        for category, triple in parsed:
            task_expected, task_variance = _calculate(triple)
            if category == 'build':
                task_expected *= factor
                task_variance *= factor * factor
            breakdown[category] += task_expected
            variance += task_variance
        return {
            'expected_hours': sum(breakdown.values(), decimal.Decimal('0')),
            'variance': variance,
            'breakdown': breakdown,
        }
