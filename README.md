<div align="center">

# Синглетный кластер B6: скрининг BP86 и уточнение B3LYP в ORCA

![ORCA](https://img.shields.io/badge/ORCA-1f6feb?style=flat-square) ![BP86/def2-SVP](https://img.shields.io/badge/BP86%2Fdef2--SVP-8250df?style=flat-square) ![B3LYP/def2-TZVP](https://img.shields.io/badge/B3LYP%2Fdef2--TZVP-8250df?style=flat-square) ![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=flat-square&logo=python&logoColor=white) ![Bash](https://img.shields.io/badge/Bash-4EAA25?style=flat-square&logo=gnubash&logoColor=white)

[Документация](#документация) · [Результат](#результат) · [Что в репозитории](#что-в-репозитории) · [Как повторить](#как-повторить) · [Ограничения](#ограничения)

</div>

Поиск низкоэнергетических геометрий нейтрального синглетного кластера B6. 108 стартовых структур оптимизированы на уровне BP86/def2-SVP, пять лучших уточнены на B3LYP/def2-TZVP с расчётом частот. Все пять оказались истинными минимумами, а их энергии после уточнения различаются меньше чем на 0.001 kcal/mol.

<p align="center">
  <img src="assets/geometries/top_geometries.svg" alt="Пять уточнённых геометрий B6" width="100%">
</p>

## Документация

| Документ | О чём |
|---|---|
| [Методика расчёта](docs/methodology.md) | Уровни теории, стартовые геометрии, статусы расчётов и проверка минимума |
| [Состав репозитория и формат данных](docs/data-format.md) | Имена структур, колонки таблиц CSV и формат файлов XYZ |
| [Как повторить расчёт](docs/reproduce.md) | Шаги расчёта по порядку, что создаёт каждый и с чем сверять |
| [Академический отчет по расчетному исследованию кластера B6](report_b6.md) | Отчёт по расчётам |
| [Top лучших геометрий B6](TOP_GEOMETRIES.md) | Пять уточнённых геометрий |
| [Top уникальных геометрий B6](TOP_UNIQUE_GEOMETRIES.md) | Группы одинаковых геометрий скрининга |

## Результат

Из 108 скрининговых оптимизаций успешно завершились 105. Лучшая по энергии структура после уточнения: `rank02_trig_bipyr_plus1_nn1.65_pert1`, `E = -148.744821580568 Hartree`, минимальная положительная частота `344.74 cm^-1`, мнимых частот нет.

| Ранг | Структура | Семейство старта | E, Hartree | ΔE, kcal/mol | G, Hartree | ΔG, kcal/mol | Мин. частота, cm^-1 |
|---:|---|---|---:|---:|---:|---:|---:|
| 1 | `rank02_trig_bipyr_plus1_nn1.65_pert1` | `trig_bipyr_plus1` | -148.744821580568 | 0.000000 | -148.74782686 | 0.953394 | 344.74 |
| 2 | `rank04_pent_pyramid_nn1.75` | `pent_pyramid` | -148.744821243065 | 0.000212 | -148.74782666 | 0.953519 | 344.75 |
| 3 | `rank01_random8_nn1.65` | `random` | -148.744821072599 | 0.000319 | -148.74934619 | 0.000000 | 344.70 |
| 4 | `rank05_pent_pyramid_nn2.20` | `pent_pyramid` | -148.744821014137 | 0.000355 | -148.74782651 | 0.953614 | 344.75 |
| 5 | `rank03_trig_bipyr_plus1_nn1.80_pert1` | `trig_bipyr_plus1` | -148.744820905870 | 0.000423 | -148.74782626 | 0.953770 | 344.73 |

Имя структуры указывает на стартовую геометрию, из которой пришла оптимизация. Энергии пяти структур почти совпадают, поэтому их следует считать одним минимумом или близкими представлениями одного минимума, которые отличаются перестановкой атомов.

Подробности: отчёт [report_b6.md](report_b6.md), сводка по геометриям [TOP_GEOMETRIES.md](TOP_GEOMETRIES.md). Те же результаты в виде HTML-страницы: [index.html](index.html).

<p align="center">
  <img src="assets/plots/refined_energy.svg" alt="Уточнённые структуры по электронной энергии" width="100%">
</p>

<p align="center">
  <img src="assets/plots/refined_gibbs.svg" alt="Уточнённые структуры по энергии Гиббса" width="100%">
</p>

## Первичный скрининг

Энергии структур после скрининга и распределение стартовых семейств среди 40 лучших:

<p align="center">
  <img src="assets/plots/screening_landscape.svg" alt="Энергии структур в скрининге" width="100%">
</p>

<p align="center">
  <img src="assets/plots/screening_families.svg" alt="Семейства стартовых геометрий среди 40 лучших структур скрининга" width="80%">
</p>

## Уникальные геометрии для следующего уточнения

В первых строках `results_b6.csv` много дублей одной и той же структуры. Чтобы не уточнять их повторно, из таблицы скрининга отобраны уникальные представители по RMSD отсортированных расстояний B-B с порогом `0.05 A`. Получилось 10 групп, первая объединяет 21 близкого кандидата из низкоэнергетической области.

<p align="center">
  <img src="assets/geometries/top_unique_geometries.svg" alt="Уникальные геометрии скрининга B6" width="100%">
</p>

<p align="center">
  <img src="assets/plots/unique_screening_energy.svg" alt="Энергии уникальных геометрий скрининга" width="100%">
</p>

Таблица: [results_b6_unique.csv](results_b6_unique.csv). Состав групп: [results_b6_unique_members.csv](results_b6_unique_members.csv). Описание: [TOP_UNIQUE_GEOMETRIES.md](TOP_UNIQUE_GEOMETRIES.md).

## Методика

Все расчёты выполнены для заряда `0` и мультиплетности `1`.

Первичный скрининг:

```text
BP86 def2-SVP def2/J RI Opt TightSCF DefGrid2 D3BJ
```

Уточнение пяти лучших структур:

```text
B3LYP def2-TZVP def2/J RIJCOSX TightOpt Freq VeryTightSCF DefGrid3 D3BJ
```

## Что в репозитории

| Путь | Что внутри |
|---|---|
| `report_b6.md` | Отчёт по расчётам |
| `TOP_GEOMETRIES.md`, `TOP_UNIQUE_GEOMETRIES.md` | Сводки по лучшим и по уникальным геометриям |
| `index.html` | HTML-страница с результатами |
| `configs/` | 108 стартовых XYZ-геометрий |
| `results_b6.csv`, `all_b6.xyz`, `best_b6.xyz` | Таблица, все геометрии и лучшая геометрия первичного скрининга |
| `results_b6_refined.csv`, `all_b6_refined.xyz`, `best_b6_refined.xyz` | То же для уточнённых расчётов |
| `results_b6_unique.csv`, `results_b6_unique_members.csv`, `all_b6_unique.xyz` | Уникальные представители скрининга и состав групп |
| `assets/` | SVG-графики, изображения геометрий, таблица `assets/data/top_geometries.csv` |
| `generate_configs.py`, `make_inputs.py`, `refine_top.py` | Генерация стартовых геометрий и входных файлов ORCA |
| `run_batch.sh` | Последовательный запуск расчётов из указанной папки |
| `analyze_screening.py`, `analyze_results.py` | Разбор результатов скрининга и уточнения |
| `select_unique_geometries.py` | Отбор уникальных геометрий и подготовка входных файлов для их уточнения |
| `unwarp_saddles.py` | Смещение структур с мнимой частотой вдоль этой моды и подготовка повторной оптимизации |
| `build_visuals.py` | Построение SVG-графиков |

Рабочие папки ORCA `jobs/` и `jobs_refined/` в репозиторий не входят: они исключены через `.gitignore`, потому что занимают около 300 MB.

## Как повторить

Нужны ORCA в `PATH`, Python 3.10 или новее и оболочка bash для `run_batch.sh`. Для генерации стартовых геометрий нужен numpy, он указан в [requirements.txt](requirements.txt).

```bash
pip install -r requirements.txt
python generate_configs.py
python make_inputs.py
./run_batch.sh jobs
python analyze_screening.py --jobs-dir jobs --out-csv results_b6.csv --out-combined all_b6.xyz --out-best best_b6.xyz
python refine_top.py --jobs-dir jobs --refined-dir jobs_refined --top 5
./run_batch.sh jobs_refined
python analyze_results.py --jobs-dir jobs_refined --out-csv results_b6_refined.csv --out-combined all_b6_refined.xyz --out-best best_b6_refined.xyz
python select_unique_geometries.py --threshold 0.05 --top 10
python build_visuals.py
```

`run_batch.sh` пропускает уже завершённые расчёты и ограничивает каждый расчёт двумя часами.

## Ограничения

- Посчитано только синглетное состояние. Чтобы судить об основном спиновом состоянии B6, нужны такие же расчёты для триплета.
- В скрининге частоты не считались. Частотная проверка сделана только для пяти уточнённых структур.
