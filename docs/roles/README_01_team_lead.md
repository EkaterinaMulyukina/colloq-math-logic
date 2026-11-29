# 1. Тимлид и интеграция

**Задача по ТЗ.** Согласовать, что передают друг другу парсер, генератор условий, решатели и интерфейс. Собрать из модулей работающее приложение и настроить общий прогон тестов.

**Что реализовано.** Один вызов `Verifier.verify(source, solver)` возвращает отчёт по всей функции. Если хотя бы одно условие опровергнуто, итог — `failed`. Если остались только доказанные и неопределённые условия, наличие `unknown` даёт итог `unknown`. Когда доказаны все условия, итог — `proved`.

**Где смотреть**

- `build_verifier()` соединяет парсер, WP, генератор и оба решателя. [verifier/app.py](../../verifier/app.py)
- `Verifier.verify()` организует проверку, `check_condition()` формирует отдельную запись, `Report` содержит общий результат. [verifier/service.py](../../verifier/service.py)
- `Program`, `VerificationCondition` и `Solver` задают границы модулей. CI запускает тесты при push и pull request. [syntax.py](../../verifier/syntax.py) · [proof.py](../../verifier/proof.py) · [ci.yml](../../.github/workflows/ci.yml)

**Проверка из корня репозитория** — `uv run pytest -q`.
