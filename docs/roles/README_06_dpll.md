# 6. Собственный булев решатель

**Задача по ТЗ.** Реализовать независимый решатель для булевых формул и сравнить его ответы с Z3.

**Что реализовано.** `DPLLSolver.check(vc)` ищет присваивание, которое делает формулу ложной. Для `p or not p` возвращает `Proved()`, для `p` — `Failed({"p": False})`. Если в формуле появляется арифметика или квантор, ответ — `Unknown` с причиной.

**Где смотреть**

- `_Tseitin.encode_negation()` переводит отрицание формулы в конъюнктивную нормальную форму. `_dpll()` обрабатывает единичные дизъюнкты и перебирает ветви с возвратом. `_assign()` упрощает формулу после выбора значения. [verifier/dpll.py](../../verifier/dpll.py)
- `test_dpll_and_z3_agree_with_truth_tables()` сверяет оба решателя с полным перебором. [tests/test_boolean_crosscheck.py](../../tests/test_boolean_crosscheck.py)

**Проверка из корня репозитория** — `uv run pytest -q tests/test_dpll.py tests/test_boolean_crosscheck.py`.
