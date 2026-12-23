"""Метод «шаг младенца – шаг великана» по методическим указаниям."""

from dataclasses import dataclass
from math import gcd

from lab_7.variants import Variant


def integer_sqrt(number: int) -> int:
    """Вернуть целую часть квадратного корня двоичным поиском."""
    if number < 0:
        raise ValueError("Подкоренное число должно быть неотрицательным.")
    if number < 2:
        return number
    low, high = 1, number // 2 + 1
    root = 0
    while low <= high:
        middle = (low + high) // 2
        if middle * middle <= number:
            root = middle
            low = middle + 1
        else:
            high = middle - 1
    return root


def modular_power(base: int, exponent: int, modulus: int) -> int:
    """Бинарное возведение в степень по модулю."""
    if modulus < 2 or exponent < 0:
        raise ValueError("Требуются модуль ≥ 2 и показатель ≥ 0.")
    result = 1
    base %= modulus
    while exponent:
        if exponent & 1:
            result = result * base % modulus
        base = base * base % modulus
        exponent >>= 1
    return result


@dataclass(frozen=True)
class LogResult:
    a: int
    b: int
    p: int
    k: int
    giant: tuple[int, ...]
    baby: tuple[int, ...]
    i: int | None
    j: int | None
    x: int | None
    variant: int | None = None


def discrete_log(a: int, b: int, p: int, variant: int | None = None) -> LogResult:
    """Найти x ≥ 0 для a^x ≡ b (mod p), если решение существует.

    Используются индексы 1..k, как в методичке. Для повторяющихся
    значений z_j сохраняется наибольший j, чтобы получить наименьший x
    при первом совпадении. Основание должно быть обратимо по модулю p.
    """
    if p < 2:
        raise ValueError("Модуль должен быть не меньше 2.")
    a %= p
    b %= p
    if gcd(a, p) != 1:
        raise ValueError("Основание должно быть взаимно простым с модулем.")
    k = integer_sqrt(p) + 1
    step = modular_power(a, k, p)
    giant: list[int] = []
    baby: list[int] = []
    y, z = 1, b
    baby_indices: dict[int, int] = {}
    for index in range(1, k + 1):
        y = y * step % p
        z = z * a % p
        giant.append(y)
        baby.append(z)
        baby_indices[z] = index

    for i, value in enumerate(giant, start=1):
        j = baby_indices.get(value)
        if j is not None:
            x = i * k - j
            if modular_power(a, x, p) != b:
                raise ArithmeticError("Проверка найденного логарифма не выполнена.")
            return LogResult(a, b, p, k, tuple(giant), tuple(baby), i, j, x, variant)
    return LogResult(a, b, p, k, tuple(giant), tuple(baby), None, None, None, variant)


def solve_variant(variant: Variant) -> LogResult:
    return discrete_log(variant.a, variant.b, variant.p, variant.number)
