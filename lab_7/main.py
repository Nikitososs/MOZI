"""Консольный интерфейс лабораторной работы № 7."""

from collections import Counter
from pathlib import Path

from lab_7.discrete_log import LogResult, discrete_log
from lab_7.variants import VARIANTS

OUTPUT_DIR = Path(__file__).resolve().parent / "outputs"
DEFAULT_VARIANT = 16


def format_summary(result: LogResult, variant: int | None = None) -> str:
    lines = ["Вычисление дискретного логарифма"]
    if variant is not None:
        lines.append(f"Вариант: {variant}")
    lines.extend(
        [
            f"a = {result.a}, b = {result.b}, p = {result.p}",
            f"k = floor(sqrt(p)) + 1 = {result.k}",
            "y_n = a^(n*k) mod p, z_n = b*a^n mod p",
            "",
        ]
    )
    counts = Counter(x for _, _, x in result.matches)
    lines.append(f"Всего совпадений: {len(result.matches)}")
    lines.append(f"Уникальных x: {len(counts)}")
    if not result.matches:
        lines.append("Решение не найдено.")
    else:
        lines.append("Статистика по x (число пар i, j):")
        for x, count in sorted(counts.items()):
            lines.append(f"x = {x}: {count}")
        lines.append("Все совпадения:")
        for i, j, x in result.matches:
            lines.append(f"i = {i}, j = {j}, y_i = z_j = {result.giant[i - 1]}, x = {x}")
    return "\n".join(lines)


def format_result(result: LogResult, variant: int | None = None) -> str:
    lines = [format_summary(result, variant)]
    lines.extend(["", "n\ty_n\tz_n"])
    z = result.b
    for n, y in enumerate(result.giant, 1):
        z = z * result.a % result.p
        lines.append(f"{n}\t{y}\t{z}")
    return "\n".join(lines) + "\n"


def save_result(result: LogResult, variant: int | None = None) -> Path:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    label = str(variant) if variant is not None else "custom"
    path = OUTPUT_DIR / f"variant_{label}_solution.txt"
    path.write_text(format_result(result, variant), encoding="utf-8")
    return path


def read_number(prompt: str, default: int | None = None) -> int | None:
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


def main() -> None:
    while True:
        print("\nЛабораторная работа № 7. Дискретный логарифм")
        print("1. Решить вариант\n2. Ввести a, b, p\n0. Выход")
        choice = input("Выбор: ").strip()
        if choice == "0":
            return
        try:
            number = None
            if choice == "1":
                number = read_number("Номер варианта", DEFAULT_VARIANT)
                if number is None:
                    continue
                if number not in VARIANTS:
                    print("Номер варианта должен быть от 1 до 30.")
                    continue
                variant = VARIANTS[number]
                result = discrete_log(variant.a, variant.b, variant.p)
            elif choice == "2":
                a = read_number("a")
                if a is None:
                    continue
                b = read_number("b")
                if b is None:
                    continue
                p = read_number("p")
                if p is None:
                    continue
                result = discrete_log(a, b, p)
            else:
                print("Неизвестный пункт меню.")
                continue
            print(format_summary(result, number))
            print(f"Протокол сохранён в {save_result(result, number)}")
        except ValueError as error:
            print(f"Ошибка: {error}")


if __name__ == "__main__":
    main()
