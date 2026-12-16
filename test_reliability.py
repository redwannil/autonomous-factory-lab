import unittest
from reliability import simulate


class FleetTest(unittest.TestCase):
    def test_no_failure(self):
        self.assertEqual(simulate(3, 1, 0, 20), (60, 0, 0))

    def test_fifo(self):
        self.assertEqual(simulate(3, 1, 1, 1), (0, 3, 10))

    def test_resume_after_ten_minutes(self):
        self.assertEqual(simulate(1, 1, 1, 12), (0, 2, 0))

    def test_invalid(self):
        with self.assertRaises(ValueError):
            simulate(staff=0)
