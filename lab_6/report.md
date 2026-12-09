{{json
{
  "discipline": "Математические основы защиты информации",
  "student": {
    "name": "Смирнов Никита Михайлович",
    "course": "2",
    "group": "ФИТ-242",
    "program": "02.03.02 Фундаментальная информатика и информационные технологии"
  },
  "teacher": {
    "title": "канд. пед. наук, доцент",
    "name": "Белим Светлана Юрьевна"
  },
  "institution": {
    "short": "ОмГТУ",
    "full_name": "Омский государственный технический университет",
    "department": "ПМиФИ",
    "city": "Омск",
    "year": "2026"
  },
  "title": "Методы факторизации числа",
  "work": {
    "type": "Лабораторная работа № 6",
    "variant": "16"
  }
}
}}

# СОДЕРЖАНИЕ

# ОСНОВНАЯ ЧАСТЬ

## Результаты варианта 16

Дата выполнения: 9 декабря 2026 г. Исходное число $m=527707$. Его разложение: $527707=523\cdot1009$.

Таблица: Результаты факторизации двумя методами

| Метод | Параметры и найденные значения | Результат |
|:---|:---|:---|
| Квадратичное решето | $a=3$, $b=5$, $c=7$; $x=766$, $z=x^2-m=59049$, $y=243$ | $p=x-y=523$, $q=x+y=1009$ |
| ρ-метод | $x_0^{(1)}=2$, $x_0^{(2)}=2$; шаг $n=24$; $a_n=293403$; $d_n=\gcd(293403,527707)=523$ | $p=523$, $q=527707/523=1009$ |

Проверки: $523\cdot1009=527707$; $243^2=59049=766^2-527707$. На шаге 24 ρ-метода НОД разности членов последовательностей с $m$ равен нетривиальному делителю 523.

## Работа приложения

Запуск: `python -m lab_6.main`. Главное меню содержит отдельные пункты «Квадратичное решето» и «ρ-метод». После выбора метода указывается вариант 1–30 или вводится произвольное составное $m$. Для решета программа запрашивает три различных простых модуля; значения по умолчанию — 3, 5 и 7. Для ρ-метода вводятся начальные члены обеих последовательностей; значения по умолчанию — 2 и 2. Результат выбранного метода и полный протокол сохраняются в `lab_6/outputs/` в отдельных файлах `variant_<номер>_quadratic_sieve.txt` и `variant_<номер>_pollard_rho.txt`.

Если квадратичное решето с выбранными модулями не находит полный квадрат, в файле записывается причина и результат ρ-метода. Для продолжения можно повторить расчёт с другими простыми модулями. В ρ-методе при $d_n=m$ или совпадении последовательностей полином меняется и поиск начинается заново.

## Реализация алгоритмов

Для квадратичного решета перебираются $x$ от $\lfloor\sqrt m\rfloor+1$ до $\lfloor(m+1)/2\rfloor$. Значение $x$ отбрасывается, если $(x^2-m)\bmod r$ не является квадратичным вычетом хотя бы по одному модулю $r\in\{a,b,c\}$. Для оставшихся кандидатов вычисляется $z=x^2-m$ и целочисленный корень $y=\lfloor\sqrt z\rfloor$. При $y^2=z$ получаются множители $x-y$ и $x+y$.

В ρ-методе медленная последовательность делает один переход $f(x)=(x^2+1)\bmod m$, быстрая — два. На каждом шаге вычисляются $a_n=|x_n^{(1)}-x_n^{(2)}|$ и $d_n=\gcd(a_n,m)$. Значение $1<d_n<m$ является делителем; второй множитель находится делением $m/d_n$.

Листинг: Целочисленный квадратный корень и проверка полного квадрата

```python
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


lower = integer_sqrt(number) + 1
upper = (number + 1) // 2
residue_sets = []
for modulus in moduli:
    residue_sets.append({value * value % modulus for value in range(modulus)})

for x in range(lower, upper + 1):
    if any(
        (x * x - number) % modulus not in residues
        for modulus, residues in zip(moduli, residue_sets, strict=True)
    ):
        continue
    z = x * x - number
    y = integer_sqrt(z)
    if y * y == z:
        p, q = x - y, x + y
        if p > 1 and q > 1 and p * q == number:
            return QuadraticSieveResult(
                number,
                moduli,
                x,
                y,
                min(p, q),
                max(p, q),
                checked,
                rejected,
                tuple(trace),
            )
```

Листинг: Шаг ρ-метода и извлечение делителя

```python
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
    if 1 < divisor < number:
        quotient = number // divisor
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
        # Цикл замкнулся без найденного множителя: меняем полином.
        break
```

Программа целиком находится в приложении `lab_6`: вычислительные функции — в `factorization.py`, меню и запись протокола — в `main.py`, числа вариантов — в `variants.py`.

# СПИСОК ЛИТЕРАТУРЫ

- Математические основы защиты информации : методические указания к лабораторным работам / Минобрнауки России, Омский государственный технический университет ; составители С. Ю. Белим, С. В. Белим. — Омск : Издательство ОмГТУ, 2023. — С. 39–43, приложение 6. — Текст : электронный.
