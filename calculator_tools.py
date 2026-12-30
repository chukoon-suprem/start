"""터미널에서 사용하는 퍼센트, 할인, 증감률, 단위 변환, 통계 도구."""

import re
import sys
from decimal import Decimal, DecimalException


INTEGER = r"(?:\d+|\d{1,3}(?:,\d{3})+)"
NUMBER = re.compile(rf"[+-]?(?:{INTEGER}(?:\.\d*)?|\.\d+)", re.ASCII)

# 같은 종류 안에서만 기준 단위(m, g, L)에 대한 배수를 비교한다.
UNITS = {
    "길이": {
        "mm": Decimal("0.001"),
        "cm": Decimal("0.01"),
        "m": 1,
        "km": 1000,
        "in": Decimal("0.0254"),
        "ft": Decimal("0.3048"),
    },
    "무게": {"mg": Decimal("0.001"), "g": 1, "kg": 1000, "t": 1_000_000},
    "부피": {"mL": Decimal("0.001"), "L": 1},
}
UNIT_ALIASES = {"ml": "mL", "l": "L", "c": "C", "f": "F", "°C": "C", "°F": "F"}

TOOLS = {
    "퍼센트": ("기준값과 비율(%)", "200 15"),
    "할인": ("정가와 할인율(%)", "50,000 15"),
    "증감률": ("이전 값과 현재 값", "80 100"),
    "변환": ("값과 변환 전후 단위", "1.25 km m"),
    "통계": ("합계와 평균을 구할 숫자들", "10 20 30"),
}
CHOICES = {str(i): name for i, name in enumerate(TOOLS, 1)}


def parse_number(text):
    if not NUMBER.fullmatch(text):
        raise ValueError("숫자를 확인하세요. 예) -3.5 또는 1,000")
    return Decimal(text.replace(",", ""))


def display(value):
    if not value:
        return "0"
    text = f"{value:,f}"
    return text.rstrip("0").rstrip(".") if "." in text else text


def convert_unit(value, source, target):
    for units in UNITS.values():
        if source in units and target in units:
            return value * units[source] / units[target]
    if source in ("C", "F") and target in ("C", "F"):
        if source == target:
            return value
        if source == "C":
            return value * 9 / 5 + 32
        return (value - 32) * 5 / 9
    raise ValueError("같은 종류의 지원 단위를 사용하세요. 예) 1.25 km m")


def calculate(tool, args):
    if tool not in TOOLS:
        raise ValueError(f"지원하는 도구는 {', '.join(TOOLS)}입니다.")
    if tool == "통계":
        if not args:
            raise ValueError("숫자를 한 개 이상 입력하세요.")
        total = sum(parse_number(item) for item in args)
        return f"합계: {display(total)}  |  평균: {display(total / len(args))}"

    if len(args) != (3 if tool == "변환" else 2):
        fields, example = TOOLS[tool]
        raise ValueError(f"입력 형식을 확인하세요. {fields} (예: {example})")

    first = parse_number(args[0])
    if tool == "변환":
        source, target = (UNIT_ALIASES.get(unit, unit) for unit in args[1:])
        result = convert_unit(first, source, target)
        return f"{display(first)} {source} = {display(result)} {target}"

    if tool == "증감률":
        current = parse_number(args[1])
        if first <= 0:
            raise ValueError("증감률의 이전 값은 0보다 커야 합니다.")
        change = (current - first) * 100 / first
        return f"증감률: {display(change)}%"

    rate = parse_number(args[1].removesuffix("%"))
    amount = first * rate / 100
    if tool == "퍼센트":
        return f"{display(first)}의 {display(rate)}% = {display(amount)}"

    if first < 0 or not 0 <= rate <= 100:
        raise ValueError("정가는 0 이상, 할인율은 0~100%로 입력하세요.")
    return f"할인 금액: {display(amount)}  |  최종 가격: {display(first - amount)}"


def show_menu():
    print("계산기 보조 도구")
    for index, name in CHOICES.items():
        fields, example = TOOLS[name]
        print(f"  {index}. {name}  ·  {fields}  (예: {name} {example})")
    print("\n변환할 수 있는 단위")
    for category, units in UNITS.items():
        print(f"  {category}  {' '.join(units)}")
    print("  온도  C F")


def read_input(prompt):
    text = input(prompt).strip()
    if text.lower() in ("q", "종료"):
        raise EOFError
    return text.split()


def run_command(tokens, *, interactive=False):
    tool = CHOICES.get(tokens[0], tokens[0])
    values = tokens[1:]
    if interactive and tool in TOOLS and not values:
        fields, example = TOOLS[tool]
        values = read_input(f"{fields} (예: {example}) > ")
    try:
        print(calculate(tool, values))
    except ValueError as error:
        print(f"오류: {error}", file=sys.stderr)
        return 1
    except DecimalException:
        print("오류: 계산할 수 있는 숫자 범위를 벗어났습니다.", file=sys.stderr)
        return 1
    return 0


def main(args):
    if args and args[0] in ("-h", "--help"):
        print("사용법: python3 calculator_tools.py [도구명 값 ...]")
        show_menu()
        return 0
    if args:
        return run_command(args)

    show_menu()
    print("\n값은 공백으로 구분하세요. 메뉴 보기: ?  |  종료: q 또는 종료")
    try:
        while True:
            tokens = read_input("\n번호 또는 도구 이름 > ")
            if tokens == ["?"]:
                show_menu()
            elif tokens:
                run_command(tokens, interactive=True)
    except (EOFError, KeyboardInterrupt):
        print()
        return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
