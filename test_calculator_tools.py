import subprocess
import sys
import unittest
from pathlib import Path

from calculator_tools import calculate


class CalculatorToolsTests(unittest.TestCase):
    def test_percent_and_discount(self):
        self.assertEqual(calculate("퍼센트", ["80", "12.5%"]), "80의 12.5% = 10")
        result = calculate("할인", ["50,000", "15"])
        self.assertIn("할인 금액: 7,500", result)
        self.assertIn("최종 가격: 42,500", result)
        self.assertIn("최종 가격: 0", calculate("할인", ["500", "100%"]))

    def test_percent_change(self):
        self.assertEqual(calculate("증감률", ["80", "100"]), "증감률: 25%")
        self.assertEqual(calculate("증감률", ["100", "80"]), "증감률: -20%")

    def test_unit_conversions(self):
        for values, expected in [
            ("1.25 km m", "1,250 m"),
            ("250 g kg", "0.25 kg"),
            ("2 L mL", "2,000 mL"),
            ("0 C F", "32 F"),
            ("212 F C", "100 C"),
        ]:
            with self.subTest(values=values):
                result = calculate("변환", values.split())
                self.assertEqual(result.split(" = ")[-1], expected)

    def test_decimal_statistics(self):
        result = calculate("통계", ["0.1", "0.2"])
        self.assertEqual(result, "합계: 0.3  |  평균: 0.15")

    def test_invalid_inputs(self):
        for command in [
            "변환 1 km kg", "변환 1 m unknown", "변환 1 m",
            "할인 100 -1", "할인 100 101%", "증감률 0 10",
            "통계", "통계 NaN", "퍼센트 1,00 10",
        ]:
            with self.subTest(command=command):
                tool, *args = command.split()
                with self.assertRaises(ValueError):
                    calculate(tool, args)

    def test_interactive_recovery(self):
        script = Path(__file__).with_name("calculator_tools.py")
        result = subprocess.run(
            [sys.executable, "-B", str(script)],
            input="증감률 0 10\n1\n320 25\n종료\n",
            text=True, capture_output=True, timeout=5, check=True,
        )
        self.assertIn("오류", result.stderr)
        self.assertIn("320의 25% = 80", result.stdout)


if __name__ == "__main__":
    unittest.main()
