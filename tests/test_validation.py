import unittest
from engine import Gate
from validation import fixture_shape


class FixtureContractTests(unittest.TestCase):
    def test_wrapper_has_a_specific_repair_error(self):
        with self.assertRaisesRegex(Gate, 'BENCHMARK_TOP_LEVEL_ARRAY_REQUIRED'):
            fixture_shape({'cases': [{}] * 12}, 10)

    def test_insufficient_array_is_not_a_wrapper_error(self):
        with self.assertRaisesRegex(Gate, 'BENCHMARK_CASE_COUNT'):
            fixture_shape([], 10)

    def test_identical_briefs_with_different_ids_are_rejected(self):
        cases = [{'id': str(i), 'brief': {'iru': 1}, 'expected_decision': 'REVIEW'} for i in range(10)]
        with self.assertRaisesRegex(Gate, 'BENCHMARK_DUPLICATE_BRIEF'):
            fixture_shape(cases, 10)
