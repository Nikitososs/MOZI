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
    assert result.matches
    assert result.matches == sorted(
        result.matches, key=lambda match: (match[2], match[0], match[1])
    )
    assert len(result.giant) == variant.p - 1
    for i, j, x in result.matches:
        assert x == i * result.k - j
        assert j in result.baby_indices[result.giant[i - 1]]
        assert pow(result.a, x, result.p) == result.b


def test_manual_example():
    result = discrete_log(6, 15, 109)
    assert result.k == 11
    assert (2, 2, 20) in result.matches
    assert result.giant[1] == 104
    assert 2 in result.baby_indices[104]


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
            result = discrete_log(a, b, p)
            assert bool(result.matches) == (b in expected)
            assert all(pow(a, x, p) == b for _, _, x in result.matches)
            expected_matches = {
                (i, j, i * result.k - j)
                for i in range(1, p)
                for j in range(1, p)
                if result.giant[i - 1] == b * pow(a, j, p) % p
            }
            assert set(result.matches) == expected_matches


@pytest.mark.parametrize("a, b, p", [(2, 1, 1), (2, 3, 4), (0, 1, 7)])
def test_invalid_inputs(a, b, p):
    with pytest.raises(ValueError):
        discrete_log(a, b, p)


def test_no_solution_and_zero_exponent():
    assert not discrete_log(4, 3, 7).matches
    assert any(x == 0 for _, _, x in discrete_log(4, 1, 7).matches)
    assert "Решение не найдено" in format_result(discrete_log(4, 3, 7))


def test_variant_is_only_used_in_report(tmp_path, monkeypatch):
    import lab_7.main as interface

    monkeypatch.setattr(interface, "OUTPUT_DIR", tmp_path)
    result = discrete_log(7, 28620, 30539)
    assert (17, 1, 2974) in result.matches
    assert "Вариант:" not in interface.format_result(result)
    assert "Вариант: 16" in interface.format_result(result, 16)
    assert interface.save_result(result, 16).name == "variant_16_solution.txt"
    assert interface.save_result(result).name == "variant_custom_solution.txt"


def test_statistics_count_all_pairs():
    from collections import Counter

    result = discrete_log(4, 1, 7)
    counts = Counter(x for _, _, x in result.matches)
    summary = format_result(result)
    assert f"Всего совпадений: {len(result.matches)}" in summary
    assert f"Уникальных x: {len(counts)}" in summary
    for x, count in counts.items():
        assert f"x = {x}: {count}\n" in summary
