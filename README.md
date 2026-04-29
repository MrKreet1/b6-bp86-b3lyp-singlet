# B6 DFT Screening and Refinement

Расчетный поиск низкоэнергетических геометрий нейтрального синглетного кластера B6: широкий скрининг 108 стартовых структур, уточнение top-5 на B3LYP/def2-TZVP и проверка частотами.

<p align="center">
  <img src="assets/geometries/top_geometries.svg" alt="Top refined B6 geometries" width="100%">
</p>

## Ключевой результат

| Показатель | Значение |
|---|---:|
| Стартовых геометрий | 108 |
| Успешных скрининговых оптимизаций | 105 |
| Уточненных top-кандидатов | 5 |
| Истинных минимумов в top-5 | 5 |
| Лучшая структура по E | `rank02_trig_bipyr_plus1_nn1.65_pert1` |
| E лучшего минимума | `-148.744821580568 Hartree` |
| Минимальная положительная частота | `344.74 cm^-1` |
| Мнимые частоты | `0` |

Полный академический отчет: [report_b6.md](report_b6.md).

Визуальная HTML-страница для GitHub Pages или локального просмотра: [index.html](index.html).

## Top-5 лучших геометрий

Имена структур отражают стартовую геометрию, из которой пришла оптимизация. После уточнения энергии top-5 практически совпадают, поэтому эти структуры лучше трактовать как один минимум или перестановочно близкие представления одного минимума.

| Ранг | Структура | Семейство старта | E, Hartree | Delta E, kcal/mol | G, Hartree | Delta G, kcal/mol | nu min, cm^-1 |
|---:|---|---|---:|---:|---:|---:|---:|
| 1 | `rank02_trig_bipyr_plus1_nn1.65_pert1` | `trig_bipyr_plus1` | -148.744821580568 | 0.000000 | -148.74782686 | 0.953394 | 344.74 |
| 2 | `rank04_pent_pyramid_nn1.75` | `pent_pyramid` | -148.744821243065 | 0.000212 | -148.74782666 | 0.953519 | 344.75 |
| 3 | `rank01_random8_nn1.65` | `random` | -148.744821072599 | 0.000319 | -148.74934619 | 0.000000 | 344.70 |
| 4 | `rank05_pent_pyramid_nn2.20` | `pent_pyramid` | -148.744821014137 | 0.000355 | -148.74782651 | 0.953614 | 344.75 |
| 5 | `rank03_trig_bipyr_plus1_nn1.80_pert1` | `trig_bipyr_plus1` | -148.744820905870 | 0.000423 | -148.74782626 | 0.953770 | 344.73 |

Подробнее по геометриям: [TOP_GEOMETRIES.md](TOP_GEOMETRIES.md).

## Top уникальных геометрий для следующего refinement

Чтобы не уточнять дубликаты из первых строк `results_b6.csv`, добавлен отбор уникальных представителей по RMSD отсортированных B-B расстояний. Порог: `0.05 A`. Получилось 10 уникальных screening-кластеров; первая структура объединяет 21 близкий кандидат из низкоэнергетической группы.

<p align="center">
  <img src="assets/geometries/top_unique_geometries.svg" alt="Top unique B6 screening geometries" width="100%">
</p>

<p align="center">
  <img src="assets/plots/unique_screening_energy.svg" alt="Top unique screening energy ranking" width="100%">
</p>

Таблица: [results_b6_unique.csv](results_b6_unique.csv).

Состав кластеров: [results_b6_unique_members.csv](results_b6_unique_members.csv).

Подробная страница: [TOP_UNIQUE_GEOMETRIES.md](TOP_UNIQUE_GEOMETRIES.md).

## Графики

### Уточнение top-5

<p align="center">
  <img src="assets/plots/refined_energy.svg" alt="Refined electronic energy ranking" width="100%">
</p>

<p align="center">
  <img src="assets/plots/refined_gibbs.svg" alt="Refined Gibbs energy ranking" width="100%">
</p>

### Первичный скрининг

<p align="center">
  <img src="assets/plots/screening_landscape.svg" alt="Screening energy landscape" width="100%">
</p>

<p align="center">
  <img src="assets/plots/screening_families.svg" alt="Geometry family distribution in screening top 40" width="80%">
</p>

## Методика

Первичный скрининг:

```text
BP86 def2-SVP def2/J RI Opt TightSCF DefGrid2 D3BJ
```

Уточнение top-5:

```text
B3LYP def2-TZVP def2/J RIJCOSX TightOpt Freq VeryTightSCF DefGrid3 D3BJ
```

Все расчеты в текущем наборе данных выполнены для заряда `0` и мультиплетности `1`.

## Структура репозитория

| Путь | Назначение |
|---|---|
| `index.html` | красивая главная страница проекта |
| `report_b6.md` | академический отчет |
| `TOP_GEOMETRIES.md` | сводка по лучшим геометриям |
| `TOP_UNIQUE_GEOMETRIES.md` | top уникальных screening-геометрий |
| `assets/plots/` | SVG-графики |
| `assets/geometries/` | SVG-визуализации геометрий |
| `assets/data/top_geometries.csv` | компактная таблица top-геометрий |
| `configs/` | стартовые XYZ-геометрии |
| `results_b6.csv` | таблица первичного скрининга |
| `results_b6_unique.csv` | top уникальных представителей скрининга |
| `results_b6_refined.csv` | таблица уточненных расчетов |
| `best_b6_refined.xyz` | лучшая геометрия после уточнения |
| `select_unique_geometries.py` | отбор уникальных геометрий и подготовка refinement inputs |
| `build_visuals.py` | генератор SVG-графиков |

Raw-директории ORCA `jobs/` и `jobs_refined/` исключены из Git через `.gitignore`, потому что содержат тяжелые производные файлы. Для публикации полного raw-набора лучше использовать GitHub Releases, Git LFS или Zenodo.

## Быстрое воспроизведение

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

Требуется ORCA в `PATH`; Python-зависимость для генерации стартовых геометрий указана в [requirements.txt](requirements.txt).
