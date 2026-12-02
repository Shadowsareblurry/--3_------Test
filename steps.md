# Как собрать и прогнать КТ3 (порядок)

Важно: before.txt и after.txt — артефакты вашего прогона, их нельзя переписывать руками.
Порядок ниже даёт оба файла за одну минуту.

## Шаг 1. Подготовить проект

1. Распакуйте архив рядом с клоном репозитория.
2. В PowerShell (пути подставьте свои):

```powershell
$src  = "C:\Users\sd131\Downloads\КТ3_Смуров"
$proj = "C:\Users\sd131\Downloads\IThub-24.3-d35bb5e907d2557f9d9d7768e1edfd814e04e9dc\КТ\КТ3\project"

# свои тесты — в tests (стартовый test_start.py НЕ трогаем, он должен остаться репозиторным)
Copy-Item "$src\tests\test_student.py" "$proj\tests\" -Force
```

## Шаг 2. Запуск ДО исправлений (before.txt)

Если в проекте ещё исходный mediapolka.py — ничего не перезаписывайте, он и нужен.
Если исходная версия уже заменена — верните её из папки `_original_for_before`:

```powershell
Copy-Item "$src\_original_for_before\mediapolka.py" "$proj\mediapolka.py" -Force
```

Затем:

```powershell
Set-Location $proj
py -3 -m unittest discover -s tests -v 2>&1 | Tee-Object before.txt
```

Ожидание по форме (не байт-в-байт): `test_issue_one_microphone ... ok`,
затем FAIL у test_b1_r2_upper_boundary_quantity_three (False is not true),
test_b2_r3_insufficient_stock_rejected (True is not false),
test_b3_r6_repeat_return_rejected (True is not false),
итог `Ran 9 tests ... FAILED (failures=3)`.

## Шаг 3. Исправленный код и запуск ПОСЛЕ (after.txt)

```powershell
Copy-Item "$src\mediapolka.py" "$proj\mediapolka.py" -Force
py -3 -m unittest discover -s tests -v 2>&1 | Tee-Object after.txt
```

Ожидание: все 9 тестов `ok`, итог `Ran 9 tests ... OK`.

## Шаг 4. Протокол и сдача

```powershell
Copy-Item "$src\protocol.md" $proj -Force
```

Сдать папку проекта (при необходимости переименуйте в `КТ3_Смуров`) с:
- исправленным `mediapolka.py`;
- `tests\` — неизменённый стартовый тест + `test_student.py`;
- `protocol.md`;
- `before.txt` и `after.txt`.

`main.py` можно приложить из репозитория, менять его не требуется.
Не включайте `__pycache__`, `.pytest_cache` и виртуальные окружения — папку `tests\__pycache__` можно удалить перед сдачей.
