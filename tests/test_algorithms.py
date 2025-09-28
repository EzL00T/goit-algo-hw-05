import sys
import unittest
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.algorithms import ALGORITHMS  # noqa: E402


class AlgorithmCorrectnessTests(unittest.TestCase):
    def setUp(self) -> None:
        self.text = "ababcabcabababd"
        self.pattern = "ababd"
        self.missing = "abcde"

    def test_algorithms_find_existing_substring(self) -> None:
        expected_index = self.text.find(self.pattern)
        for name, func in ALGORITHMS.items():
            with self.subTest(algorithm=name):
                self.assertEqual(func(self.text, self.pattern), expected_index)

    def test_algorithms_return_minus_one_for_missing_pattern(self) -> None:
        for name, func in ALGORITHMS.items():
            with self.subTest(algorithm=name):
                self.assertEqual(func(self.text, self.missing), -1)

    def test_empty_pattern_returns_zero(self) -> None:
        for name, func in ALGORITHMS.items():
            with self.subTest(algorithm=name):
                self.assertEqual(func(self.text, ""), 0)


if __name__ == "__main__":
    unittest.main()
