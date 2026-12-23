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
    baby_indices: dict[int, list[int]]
    matches: list[tuple[int, int, int]]


def discrete_log(a: int, b: int, p: int) -> LogResult:
    """Найти все совпадения при 1 ≤ i,j < p и отсортировать их по x, i, j.

    В matches сохраняются тройки (i, j, x), где x = i*k - j.
    При расширенном диапазоне индексов x может быть отрицательным.
    Основание должно быть обратимо по модулю p.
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
    y, z = 1, b
    baby_indices: dict[int, list[int]] = {}
    for index in range(1, p):
        y = y * step % p
        z = z * a % p
        giant.append(y)
        baby_indices.setdefault(z, []).append(index)

    matches: list[tuple[int, int, int]] = []
    for i, value in enumerate(giant, start=1):
        for j in baby_indices.get(value, []):
            x = i * k - j
            matches.append((i, j, x))
    matches.sort(key=lambda match: (match[2], match[0], match[1]))
    return LogResult(a, b, p, k, tuple(giant), baby_indices, matches)
