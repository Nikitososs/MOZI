"""Метод «шаг младенца – шаг великана» по методическим указаниям."""

from dataclasses import dataclass
from math import gcd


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
    matches: list[tuple[int, int, int]]


def discrete_log(a: int, b: int, p: int) -> LogResult:
    """Найти x ≥ 0 для a^x ≡ b (mod p), если решение существует.

    Используются индексы 1..k, как в методичке. Все совпадения
    сохраняются в matches в виде (i, j, x). Основание должно быть
    обратимо по модулю p.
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
    baby_indices: dict[int, list[int]] = {}
    for index in range(1, k + 1):
        y = y * step % p
        z = z * a % p
        giant.append(y)
        baby.append(z)
        baby_indices.setdefault(z, []).append(index)

    matches: list[tuple[int, int, int]] = []
    for i, value in enumerate(giant, start=1):
        for j in baby_indices.get(value, []):
            x = i * k - j
            matches.append((i, j, x))
    return LogResult(a, b, p, k, tuple(giant), tuple(baby), matches)
