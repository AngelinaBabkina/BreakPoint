import unittest
from decimal import Decimal
from calculations import calculate, to_kopecks, fmt


class CalculationTests(unittest.TestCase):
    def test_acceptance_example(self):
        r = calculate(100000, 60000, 8000000, 250)
        self.assertEqual(r['break_even_units'], 200)
        self.assertEqual(r['break_even_revenue'], Decimal('200000'))
        self.assertEqual(r['profit'], Decimal('20000'))
        self.assertEqual(r['safety'], Decimal('50000'))
        self.assertEqual(r['safety_pct'], Decimal('20'))

    def test_below_break_even_profit_is_negative(self):
        r = calculate(100000, 60000, 8000000, 100)
        self.assertEqual(r['profit'], Decimal('-40000'))
        self.assertEqual(r['safety'], Decimal('-100000'))

    def test_fractional_break_even_rounds_up_for_units(self):
        r = calculate(10000, 4000, 10001, 1)
        self.assertEqual(r['break_even_exact'], Decimal('1.666833333333333333333333333'))
        self.assertEqual(r['break_even_units'], 2)

    def test_equal_price_and_variable_cost_with_fixed_cost_has_no_finite_point(self):
        r = calculate(10000, 10000, 100000, 10)
        self.assertEqual(r['status'], 'no_finite')
        self.assertIsNone(r['break_even_units'])

    def test_price_below_variable_cost_has_no_finite_point(self):
        r = calculate(9000, 9500, 50000, 180)
        self.assertEqual(r['status'], 'no_finite')
        self.assertLess(r['profit'], 0)

    def test_zero_fixed_cost_and_positive_margin(self):
        r = calculate(10000, 5000, 0, 10)
        self.assertEqual(r['break_even_units'], 0)
        self.assertEqual(r['status'], 'zero_fixed')
        self.assertEqual(r['break_even_revenue'], Decimal(0))

    def test_zero_margin_and_zero_fixed_cost(self):
        r = calculate(10000, 10000, 0, 10)
        self.assertEqual(r['status'], 'always_zero')
        self.assertIsNone(r['break_even_units'])
        self.assertEqual(r['profit'], Decimal(0))

    def test_zero_plan_has_no_safety_percentage(self):
        r = calculate(10000, 5000, 10000, 0)
        self.assertIsNone(r['safety_pct'])

    def test_decimal_conversion(self):
        self.assertEqual(to_kopecks('12.34'), 1234)
        self.assertEqual(to_kopecks('12,34'), 1234)

    def test_rejects_fraction_of_kopeck(self):
        with self.assertRaises(ValueError):
            to_kopecks('12.345')

    def test_rejects_invalid_and_non_finite_money(self):
        for value in ('', 'abc', 'NaN', 'Infinity', '-1'):
            with self.subTest(value=value), self.assertRaises(ValueError):
                to_kopecks(value)

    def test_rejects_invalid_calculation_inputs(self):
        for args in ((0, 0, 0, 0), (100, -1, 0, 0), (100, 0, -1, 0), (100, 0, 0, -1), (100, 0, 0, 1.5)):
            with self.subTest(args=args), self.assertRaises(ValueError):
                calculate(*args)

    def test_format_always_shows_two_decimal_places(self):
        self.assertEqual(fmt(Decimal('1234')), '1 234,00 ₽')


if __name__ == '__main__':
    unittest.main()
