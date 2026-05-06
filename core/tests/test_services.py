from datetime import date, time
from django.test import TestCase
from core.services import (
    normalize_plate,
    get_last_digit,
    is_in_restricted_time,
    check_circulation,
)


class NormalizePlateTests(TestCase):
    def test_removes_hyphen_and_spaces(self):
        self.assertEqual(normalize_plate("ABC-1234"), "ABC1234")
        self.assertEqual(normalize_plate("ABC 1234"), "ABC1234")

    def test_uppercases(self):
        self.assertEqual(normalize_plate("abc1234"), "ABC1234")


class GetLastDigitTests(TestCase):
    def test_extracts_last_digit(self):
        self.assertEqual(get_last_digit("ABC1234"), 4)

    def test_returns_none_when_no_digits(self):
        self.assertIsNone(get_last_digit("ABC"))


class IsInRestrictedTimeTests(TestCase):
    def test_inside_morning_range(self):
        self.assertTrue(is_in_restricted_time(time(8, 0)))

    def test_outside_ranges(self):
        self.assertFalse(is_in_restricted_time(time(12, 0)))

    def test_exact_start_included(self):
        self.assertTrue(is_in_restricted_time(time(7, 0)))

    def test_exact_end_excluded(self):
        self.assertFalse(is_in_restricted_time(time(9, 30)))

    def test_exact_afternoon_start_included(self):
        self.assertTrue(is_in_restricted_time(time(16, 0)))

    def test_exact_afternoon_end_excluded(self):
        self.assertFalse(is_in_restricted_time(time(19, 30)))


class CheckCirculationTests(TestCase):
    def test_monday_digit_1_at_08_restricted(self):
        result = check_circulation("PBA-1231", date(2026, 5, 4), time(8, 0))
        self.assertFalse(result["can_circulate"])
        self.assertIn("restringido", result["reason"])

    def test_monday_digit_1_at_12_free(self):
        result = check_circulation("PBA1231", date(2026, 5, 4), time(12, 0))
        self.assertTrue(result["can_circulate"])
        self.assertEqual(result["reason"], "Fuera del horario de restricción.")

    def test_monday_digit_3_at_08_free(self):
        result = check_circulation("PBA1233", date(2026, 5, 4), time(8, 0))
        self.assertTrue(result["can_circulate"])
        self.assertIn("no está restringido", result["reason"])

    def test_friday_digit_0_at_17_restricted(self):
        result = check_circulation("PBA1230", date(2026, 5, 8), time(17, 0))
        self.assertFalse(result["can_circulate"])
        self.assertIn("restringido", result["reason"])

    def test_saturday_digit_1_at_08_free(self):
        result = check_circulation("PBA1231", date(2026, 5, 9), time(8, 0))
        self.assertTrue(result["can_circulate"])
        self.assertEqual(result["reason"], "Fin de semana: sin restricción.")

    def test_sunday_digit_0_at_17_free(self):
        result = check_circulation("PBA1230", date(2026, 5, 10), time(17, 0))
        self.assertTrue(result["can_circulate"])
        self.assertEqual(result["reason"], "Fin de semana: sin restricción.")

    def test_edge_07_00_exact_restricted(self):
        result = check_circulation("PBA1231", date(2026, 5, 4), time(7, 0))
        self.assertFalse(result["can_circulate"])

    def test_edge_09_30_exact_free(self):
        result = check_circulation("PBA1231", date(2026, 5, 4), time(9, 30))
        self.assertTrue(result["can_circulate"])

    def test_edge_16_00_exact_restricted(self):
        result = check_circulation("PBA1237", date(2026, 5, 7), time(16, 0))
        self.assertFalse(result["can_circulate"])

    def test_edge_19_30_exact_free(self):
        result = check_circulation("PBA1237", date(2026, 5, 7), time(19, 30))
        self.assertTrue(result["can_circulate"])

    def test_plate_with_hyphen_is_normalized(self):
        result = check_circulation("ABC-1234", date(2026, 5, 5), time(12, 0))
        self.assertEqual(result["plate_normalized"], "ABC1234")

    def test_plate_lowercase(self):
        result = check_circulation("abc1234", date(2026, 5, 5), time(12, 0))
        self.assertEqual(result["plate_normalized"], "ABC1234")

    def test_invalid_plate_no_digits(self):
        result = check_circulation("ABC", date(2026, 5, 4), time(8, 0))
        self.assertIsNone(result["can_circulate"])
        self.assertIn("inválido", result["reason"])
