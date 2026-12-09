"""Консольное приложение для лабораторной работы № 6."""

from __future__ import annotations

from pathlib import Path

from lab_6.factorization import PollardRhoResult, QuadraticSieveResult, pollard_rho, quadratic_sieve
from lab_6.variants import VARIANTS

OUTPUT_DIR = Path(__file__).resolve().parent / "outputs"
DEFAULT_VARIANT = 16


def read_integer(prompt: str, default: int | None = None) -> int | None:
    hint = f" [{default}]" if default is not None else ""
    raw = input(f"{prompt}{hint} (q — назад): ").strip()
    if raw.lower() == "q":
        return None
    if not raw and default is not None:
        return default
    try:
        return int(raw)
    except ValueError:
        print("Введите целое число.")
        return None


def choose_number() -> tuple[int, int | None] | None:
    print("\nИСХОДНОЕ ЧИСЛО")
    print("1. Выбрать вариант из методички (1–30)")
    print("2. Ввести m вручную")
    print("0. Назад")
    choice = input("Выберите действие: ").strip()
    if choice == "0":
        return None
    if choice == "1":
        variant = read_integer("Номер варианта", DEFAULT_VARIANT)
        if variant is None:
            return None
        if variant not in VARIANTS:
            print("В таблице методички есть варианты от 1 до 30.")
            return None
        return VARIANTS[variant], variant
    if choice == "2":
        number = read_integer("Введите составное число m")
        return (number, None) if number is not None else None
    print("Выберите 1, 2 или 0.")
    return None


def _report_header(number: int, variant: int | None, method: str) -> list[str]:
    lines = [f"Лабораторная работа № 6 — {method}"]
    if variant is not None:
        lines.append(f"Вариант: {variant}")
    lines.append(f"Исходное число: m = {number}")
    return lines


def format_sieve_report(
    number: int,
    variant: int | None,
    result: QuadraticSieveResult | None,
    error: str | None,
) -> str:
    lines = _report_header(number, variant, "метод квадратичного решета")
    if result is None:
        lines.append(f"Результат: {error}")
    else:
        lines.extend(
            (
                f"Модули решёт: a={result.moduli[0]}, b={result.moduli[1]}, c={result.moduli[2]}",
                f"x={result.x}, z=x²−m={result.x**2 - number}, y={result.y}",
                f"p={result.p}, q={result.q}",
                (
                    f"Проверено значений x: {result.candidates_checked}; "
                    f"отсеяно решётами: {result.rejected_by_sieves}"
                ),
            )
        )
        lines.extend(f"{index}. {entry}" for index, entry in enumerate(result.trace, 1))
    return "\n".join(lines) + "\n"


def format_rho_report(
    number: int,
    variant: int | None,
    result: PollardRhoResult | None,
    error: str | None,
) -> str:
    lines = _report_header(number, variant, "ρ-метод факторизации")
    if result is None:
        lines.append(f"Результат: {error}")
    else:
        lines.extend(
            (
                f"Начальные члены: x₀⁽¹⁾={result.x0}, x₀⁽²⁾={result.y0}",
                f"Результат получен на шаге: n={result.step}",
                f"aₙ={result.difference}, dₙ={result.divisor}",
                f"p={result.p}, q={result.q}",
                f"Использован полином: f(x)=({result.polynomial_a}x²+{result.polynomial_c}) mod m",
                f"Число перезапусков: {result.restarts}",
            )
        )
        lines.extend(f"{index}. {entry}" for index, entry in enumerate(result.trace, 1))
    return "\n".join(lines) + "\n"


def save_result(number: int, variant: int | None, method: str, content: str) -> Path:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    prefix = f"variant_{variant}" if variant is not None else f"custom_{number}"
    filename = f"{prefix}_{method}.txt"
    output_path = OUTPUT_DIR / filename
    output_path.write_text(content, encoding="utf-8")
    return output_path


def run_quadratic_sieve() -> None:
    selected = choose_number()
    if selected is None:
        return
    number, variant = selected
    print("\nНАСТРОЙКА КВАДРАТИЧНОГО РЕШЕТА")
    values = [
        read_integer(f"Простой модуль {label}", default)
        for label, default in zip("abc", (3, 5, 7), strict=True)
    ]
    if any(value is None for value in values):
        return
    moduli = (values[0], values[1], values[2])

    result = None
    error_message = None
    try:
        result = quadratic_sieve(number, moduli)  # type: ignore[arg-type]
    except ValueError as error:
        error_message = str(error)
    content = format_sieve_report(number, variant, result, error_message)
    print("\n" + content)
    print(f"Протокол сохранён: {save_result(number, variant, 'quadratic_sieve', content)}")


def run_pollard_rho() -> None:
    selected = choose_number()
    if selected is None:
        return
    number, variant = selected
    print("\nНАЧАЛЬНЫЕ ЧЛЕНЫ ρ-МЕТОДА")
    x0 = read_integer("Начальный член первой последовательности x₀⁽¹⁾", 2)
    y0 = (
        read_integer("Начальный член второй последовательности x₀⁽²⁾", 2)
        if x0 is not None
        else None
    )
    if x0 is None or y0 is None:
        return

    result = None
    error_message = None
    try:
        result = pollard_rho(number, x0, y0)
    except ValueError as error:
        error_message = str(error)
    content = format_rho_report(number, variant, result, error_message)
    print("\n" + content)
    print(f"Протокол сохранён: {save_result(number, variant, 'pollard_rho', content)}")


def main() -> None:
    try:
        while True:
            print("\n" + "=" * 66)
            print("ЛАБОРАТОРНАЯ РАБОТА № 6 — МЕТОДЫ ФАКТОРИЗАЦИИ ЧИСЛА")
            print("1. Квадратичное решето")
            print("2. ρ-метод")
            print("0. Выход")
            choice = input("Выберите пункт меню: ").strip()
            if choice == "1":
                run_quadratic_sieve()
            elif choice == "2":
                run_pollard_rho()
            elif choice == "0":
                print("Работа завершена.")
                return
            else:
                print("Выберите 1, 2 или 0.")
    except EOFError:
        print("\nВвод завершён.")


if __name__ == "__main__":
    main()
