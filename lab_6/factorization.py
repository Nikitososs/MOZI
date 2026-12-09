"""Алгоритмы факторизации из лабораторной работы № 6."""

from __future__ import annotations

from dataclasses import dataclass
from math import gcd


@dataclass(frozen=True)
class QuadraticSieveResult:
    number: int
    moduli: tuple[int, int, int]
    x: int
    y: int
    p: int
    q: int
    candidates_checked: int
    rejected_by_sieves: int
    trace: tuple[str, ...]


@dataclass(frozen=True)
class PollardRhoResult:
    number: int
    p: int
    q: int
    x0: int
    y0: int
    step: int
    x: int
    y: int
    difference: int
    divisor: int
    polynomial_a: int
    polynomial_c: int
    restarts: int
    trace: tuple[str, ...]


def integer_sqrt(number: int) -> int:
    """Вычислить floor(sqrt(number)) целочисленным двоичным поиском."""
    if number < 0:
        raise ValueError("Корень отрицательного числа не определён.")
    if number < 2:
        return number

    low, high = 1, number
    root = 0
    while low <= high:
        middle = (low + high) // 2
        if middle * middle <= number:
            root = middle
            low = middle + 1
        else:
            high = middle - 1
    return root


def is_prime(number: int) -> bool:
    """Проверить простоту числа делением нечётными кандидатами до корня."""
    if number < 2:
        return False
    if number in (2, 3):
        return True
    if number % 2 == 0:
        return False
    divisor = 3
    limit = integer_sqrt(number)
    while divisor <= limit:
        if number % divisor == 0:
            return False
        divisor += 2
    return True


def _validate_composite(number: int) -> None:
    if number < 4:
        raise ValueError("Для факторизации требуется составное число не меньше 4.")
    if is_prime(number):
        raise ValueError(f"Число {number} простое, у него нет нетривиальных множителей.")


def quadratic_sieve(number: int, moduli: tuple[int, int, int] = (3, 5, 7)) -> QuadraticSieveResult:
    """Найти множители поиском x²−m, являющегося полным квадратом.

    Квадратичные решета отбрасывают x, для которых x²−m не является
    квадратичным вычетом хотя бы по одному из выбранных модулей.
    """
    _validate_composite(number)
    if len(moduli) != 3 or len(set(moduli)) != 3:
        raise ValueError("Нужно указать три различных модуля решета.")
    for modulus in moduli:
        if not is_prime(modulus):
            raise ValueError(f"Модуль решета {modulus} должен быть простым числом.")
        if number % modulus == 0:
            raise ValueError(f"Модуль решета {modulus} делит m; выберите другой модуль.")

    trace = [f"m = {number}; модули решёт: {moduli}."]
    residue_sets: list[set[int]] = []
    for modulus in moduli:
        square_residues = {value * value % modulus for value in range(modulus)}
        residue_sets.append(square_residues)
        trace.append(
            f"Модуль {modulus}: квадратичные вычеты {sorted(square_residues)}; "
            f"вычеркиваем x, если (x²−m) mod {modulus} не входит в этот набор."
        )

    lower = integer_sqrt(number) + 1
    upper = (number + 1) // 2
    checked = 0
    rejected = 0
    trace.append(f"Интервал проверки x: от {lower} до {upper} включительно.")

    for x in range(lower, upper + 1):
        checked += 1
        failed_modulus = next(
            (
                modulus
                for modulus, residues in zip(moduli, residue_sets, strict=True)
                if (x * x - number) % modulus not in residues
            ),
            None,
        )
        if failed_modulus is not None:
            rejected += 1
            continue

        z = x * x - number
        y = integer_sqrt(z)
        trace.append(f"Кандидат x={x} прошёл решета: z=x²−m={z}, floor(sqrt(z))={y}.")
        if y * y != z:
            trace.append(f"{z} не является полным квадратом; проверяем следующий кандидат.")
            continue

        p, q = x - y, x + y
        if p > 1 and q > 1 and p * q == number:
            trace.append(f"Найден полный квадрат z=y²={y * y}; p=x−y={p}, q=x+y={q}.")
            return QuadraticSieveResult(
                number, moduli, x, y, min(p, q), max(p, q), checked, rejected, tuple(trace)
            )
        trace.append("Полученные x−y и x+y не дают нетривиальное разложение; продолжаем поиск.")

    raise ValueError(
        "Квадратичное решето с этими модулями не нашло разложения. "
        "Повторите расчёт с другими простыми модулями."
    )


def pollard_rho(
    number: int,
    x0: int = 2,
    y0: int = 2,
    max_steps: int = 100_000,
) -> PollardRhoResult:
    """Факторизовать число ρ-методом Флойда с f(x)=(x²+1) mod m."""
    _validate_composite(number)
    if max_steps < 1:
        raise ValueError("Лимит шагов должен быть положительным.")

    trace = [f"m={number}; x₀⁽¹⁾={x0}; x₀⁽²⁾={y0}; начальная f(x)=(x²+1) mod m."]
    polynomial_a, polynomial_c = 1, 1
    restarts = 0
    while restarts < 100:
        x, y = x0 % number, y0 % number
        if restarts:
            trace.append(f"Перезапуск {restarts}: f(x)=({polynomial_a}x²+{polynomial_c}) mod m.")
        for step in range(1, max_steps + 1):
            x = _polynomial(x, polynomial_a, polynomial_c, number)
            y = _polynomial(
                _polynomial(y, polynomial_a, polynomial_c, number),
                polynomial_a,
                polynomial_c,
                number,
            )
            difference = abs(x - y)
            divisor = gcd(difference, number)
            trace.append(
                f"Шаг {step}: x⁽¹⁾={x}, x⁽²⁾={y}, aₙ=|x⁽¹⁾−x⁽²⁾|={difference}, "
                f"dₙ=НОД({difference}, {number})={divisor}."
            )
            if 1 < divisor < number:
                quotient = number // divisor
                trace.append(f"Найден делитель dₙ={divisor}; второй множитель {quotient}.")
                return PollardRhoResult(
                    number,
                    min(divisor, quotient),
                    max(divisor, quotient),
                    x0,
                    y0,
                    step,
                    x,
                    y,
                    difference,
                    divisor,
                    polynomial_a,
                    polynomial_c,
                    restarts,
                    tuple(trace),
                )
            if divisor == number or x == y:
                trace.append("Получено dₙ=m или совпадение последовательностей; меняем f(x).")
                break
        else:
            trace.append(f"Достигнут лимит {max_steps} шагов; меняем f(x).")

        restarts += 1
        polynomial_a, polynomial_c = 1 + (restarts // 5), 1 + restarts % 5

    raise ValueError("ρ-метод не нашёл делитель за 100 запусков; задайте другие начальные члены.")


def _polynomial(value: int, coefficient_a: int, coefficient_c: int, modulus: int) -> int:
    return (coefficient_a * value * value + coefficient_c) % modulus
