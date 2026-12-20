# housing_project — производственная практика ПМ.03 (ДИН-409-О)

Модуль анализа набора данных California Housing (20 640 строк) и сценарии
контроля качества: метрики и Quality Gate, тесты, профилирование, аудит зависимостей.

## Состав

| Путь | Назначение |
|------|------------|
| `src/housing_v1.py` | Первая версия: нарушения DRY и 5 скрытых логических ошибок (намеренно) |
| `src/housing_v2.py` | Версия после ревью и рефакторинга (Quality Gate пройден) |
| `src/housing_v3.py` | Оптимизированная версия (векторизация pandas) |
| `tests/` | Тесты pytest: `test_v1_defects.py` (падают на v1), `test_housing.py` (v2, v3) |
| `tools/quality_gate.py` | Radon + Flake8 + Pylint + jscpd, технический долг (SQALE), Quality Gate |
| `tools/make_big.py` | Увеличенная выборка `data/housing_x10.csv` (206 400 строк) |
| `tools/profile_run.py`, `tools/lp_v2.py`, `tools/bench.py` | cProfile, line_profiler, замер времени |
| `tools/audit_summary.py` | Сводка отчёта pip-audit по пакетам |
| `tools/plot_metrics.py`, `tools/dashboard.py` | Графики и HTML-панель `reports/dashboard.html` |
| `tools/get_data.py` | Загрузка исходного CSV |
| `review/code_review_v1.md` | Протокол командного ревью первой версии |
| `requirements_old.txt` | Исходные (уязвимые) версии зависимостей — для аудита |
| `requirements.txt`, `requirements-dev.txt` | Обновлённые зависимости и инструменты анализа |
| `reports/` | Сохранённые отчёты инструментов |

## Запуск (Windows, PowerShell, из корня проекта)

```powershell
py -3 -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements-dev.txt
# Node.js нужен только для поиска дубликатов jscpd (запускается через npx jscpd@4.3.0)

python src\housing_v1.py                 # версия с ошибками
python src\housing_v3.py                 # исправленная и оптимизированная
python tools\quality_gate.py src\housing_v1.py src\housing_v2.py src\housing_v3.py
pytest -q tests\test_v1_defects.py       # 5 failed — ошибки v1
pytest tests\test_housing.py --cov=src   # 10 passed
python tools\make_big.py                 # 206 400 строк
python tools\profile_run.py housing_v2   # долго (~50 с): узкое место iterrows
python tools\profile_run.py housing_v3
python tools\lp_v2.py
pip-audit --no-deps --disable-pip -r requirements_old.txt
pip-audit --no-deps --disable-pip -r requirements.txt
python tools\plot_metrics.py
python tools\dashboard.py                # открыть reports\dashboard.html в браузере
```

В Linux/macOS — те же команды с `/` в путях и `source .venv/bin/activate`.
