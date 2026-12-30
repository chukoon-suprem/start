"""두 수의 사칙연산을 지원하는 터미널 계산기."""

import re
from decimal import Decimal, DecimalException


NUMBER = r"[+-]?(?:\d+(?:\.\d*)?|\.\d+)"
EXPRESSION = re.compile(rf"({NUMBER})\s*([+\-*/×÷])\s*({NUMBER})")


def calculate(expression):
    match = EXPRESSION.fullmatch(expression.strip())
    if not match:
        raise ValueError("숫자 두 개와 연산자 하나를 입력하세요. 예) 12.5 * 4")

    left, operator, right = match.groups()
    a, b = Decimal(left), Decimal(right)

    if operator == "+":
        return a + b
    if operator == "-":
        return a - b
    if operator in ("*", "×"):
        return a * b
    if b == 0:
        raise ZeroDivisionError("0으로 나눌 수 없습니다.")
    return a / b


def main():
    print("사칙연산 계산기 (+, -, *, /)")
    print("예) 12.5 * 4  |  종료하려면 q를 입력하세요.")

    while True:
        try:
            expression = input("계산식 > ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if expression.lower() in ("q", "종료"):
            break
        if not expression:
            continue

        try:
            result = calculate(expression)
        except (ValueError, ZeroDivisionError) as error:
            print(error)
        except DecimalException:
            print("계산할 수 있는 숫자 범위를 벗어났습니다.")
        else:
            print(f"결과: {result.normalize():f}" if result else "결과: 0")


if __name__ == "__main__":
    main()
