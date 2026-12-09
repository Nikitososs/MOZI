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


def format_report(
    number: int,
    variant: int | None,
    sieve_result: QuadraticSieveResult | None,
    sieve_error: str | None,
    rho_result: PollardRhoResult | None,
    rho_error: str | None,
) -> str:
    lines = ["Лабораторная работа № 6 — методы факторизации числа"]
    if variant is not None:
        lines.append(f"Вариант: {variant}")
    lines.append(f"Исходное число: m = {number}")

    lines.extend(("", "Метод квадратичного решета"))
    if sieve_result is None:
        lines.append(f"Результат: {sieve_error}")
    else:
        lines.extend(
            (
                (
                    f"Модули решёт: a={sieve_result.moduli[0]}, b={sieve_result.moduli[1]}, "
                    f"c={sieve_result.moduli[2]}"
                ),
                f"x={sieve_result.x}, y={sieve_result.y}",
                f"p={sieve_result.p}, q={sieve_result.q}",
                (
                    f"Проверено значений x: {sieve_result.candidates_checked}; "
                    f"отсеяно решётами: {sieve_result.rejected_by_sieves}"
                ),
            )
        )
        lines.extend(f"  {index}. {entry}" for index, entry in enumerate(sieve_result.trace, 1))

    lines.extend(("", "ρ-метод факторизации"))
    if rho_result is None:
        lines.append(f"Результат: {rho_error}")
    else:
        lines.extend(
            (
                f"Начальные члены: x₀⁽¹⁾={rho_result.x0}, x₀⁽²⁾={rho_result.y0}",
                f"Результат получен на шаге: n={rho_result.step}",
                f"aₙ={rho_result.difference}, dₙ={rho_result.divisor}",
                f"p={rho_result.p}, q={rho_result.q}",
                f"Использован полином: f(x)=({rho_result.polynomial_a}x²+{rho_result.polynomial_c}) mod m",
                f"Число перезапусков: {rho_result.restarts}",
            )
        )
        lines.extend(f"  {index}. {entry}" for index, entry in enumerate(rho_result.trace, 1))
    return "\n".join(lines) + "\n"


def save_result(number: int, variant: int | None, content: str) -> Path:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    filename = (
        f"variant_{variant}_solution.txt"
        if variant is not None
        else f"custom_{number}_solution.txt"
    )
    output_path = OUTPUT_DIR / filename
    output_path.write_text(content, encoding="utf-8")
    return output_path


def run_factorization() -> None:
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

    print("\nНАЧАЛЬНЫЕ ЧЛЕНЫ ρ-МЕТОДА")
    x0 = read_integer("Начальный член первой последовательности x₀⁽¹⁾", 2)
    y0 = (
        read_integer("Начальный член второй последовательности x₀⁽²⁾", 2)
        if x0 is not None
        else None
    )
    if x0 is None or y0 is None:
        return

    sieve_result = None
    sieve_error = None
    try:
        sieve_result = quadratic_sieve(number, moduli)  # type: ignore[arg-type]
    except ValueError as error:
        sieve_error = str(error)

    rho_result = None
    rho_error = None
    try:
        rho_result = pollard_rho(number, x0, y0)
    except ValueError as error:
        rho_error = str(error)

    content = format_report(number, variant, sieve_result, sieve_error, rho_result, rho_error)
    print("\n" + content)
    print(f"Полный протокол сохранён: {save_result(number, variant, content)}")


def main() -> None:
    try:
        while True:
            print("\n" + "=" * 66)
            print("ЛАБОРАТОРНАЯ РАБОТА № 6 — МЕТОДЫ ФАКТОРИЗАЦИИ ЧИСЛА")
            print("1. Факторизовать вариант или произвольное число")
            print("0. Выход")
            choice = input("Выберите пункт меню: ").strip()
            if choice == "1":
                run_factorization()
            elif choice == "0":
                print("Работа завершена.")
                return
            else:
                print("Выберите 1 или 0.")
    except EOFError:
        print("\nВвод завершён.")


if __name__ == "__main__":
    main()
