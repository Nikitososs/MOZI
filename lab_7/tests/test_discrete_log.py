import pytest

from lab_7.discrete_log import (
    discrete_log,
    integer_sqrt,
    modular_power,
)
from lab_7.main import format_result
from lab_7.variants import VARIANTS


@pytest.mark.parametrize("number", [0, 1, 2, 3, 4, 15, 16, 17, 30539, 10**50])
def test_integer_sqrt(number):
    root = integer_sqrt(number)
    assert root * root <= number < (root + 1) ** 2


def test_invalid_root():
    with pytest.raises(ValueError):
        integer_sqrt(-1)


@pytest.mark.parametrize("base, exponent, modulus", [(6, 20, 109), (7, 2974, 30539), (0, 0, 2)])
def test_modular_power(base, exponent, modulus):
    assert modular_power(base, exponent, modulus) == pow(base, exponent, modulus)


@pytest.mark.parametrize("number", range(1, 31))
def test_all_variants(number):
    variant = VARIANTS[number]
    result = discrete_log(variant.a, variant.b, variant.p)
    assert result.x is not None
    assert result.i is not None and result.j is not None
    assert result.x == result.i * result.k - result.j
    assert result.giant[result.i - 1] == result.baby[result.j - 1]
    assert pow(result.a, result.x, result.p) == result.b


def test_manual_example():
    result = discrete_log(6, 15, 109)
    assert (result.k, result.i, result.j, result.x) == (11, 2, 2, 20)
    assert result.giant[1] == result.baby[1] == 104


@pytest.mark.parametrize("p", range(2, 25))
def test_small_moduli_against_exhaustive_search(p):
    from math import gcd

    for a in range(1, p):
        if gcd(a, p) != 1:
            continue
        expected = {}
        for x in range(p):
            expected.setdefault(pow(a, x, p), x)
        for b in range(p):
            assert discrete_log(a, b, p).x == expected.get(b)


@pytest.mark.parametrize("a, b, p", [(2, 1, 1), (2, 3, 4), (0, 1, 7)])
def test_invalid_inputs(a, b, p):
    with pytest.raises(ValueError):
        discrete_log(a, b, p)


def test_no_solution_and_zero_exponent():
    assert discrete_log(4, 3, 7).x is None
    assert discrete_log(4, 1, 7).x == 0
    assert "Решение не найдено" in format_result(discrete_log(4, 3, 7))


def test_variant_is_only_used_in_report(tmp_path, monkeypatch):
    import lab_7.main as interface

    monkeypatch.setattr(interface, "OUTPUT_DIR", tmp_path)
    result = discrete_log(7, 28620, 30539)
    assert result.x == 2974
    assert "Вариант:" not in interface.format_result(result)
    assert "Вариант: 16" in interface.format_result(result, 16)
    assert interface.save_result(result, 16).name == "variant_16_solution.txt"
    assert interface.save_result(result).name == "variant_custom_solution.txt"
