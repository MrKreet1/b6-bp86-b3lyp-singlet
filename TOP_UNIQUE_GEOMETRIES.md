# Top уникальных геометрий B6

Эта страница заменяет подход "уточнять первые top-5 строк" на более корректный подход: уточнять top уникальных геометрий. Уникальность определена по RMSD между отсортированными векторами 15 попарных расстояний B-B. Такой дескриптор не зависит от переноса, поворота и перестановки атомов.

Использованный порог:

```text
distance-vector RMSD <= 0.05 A
```

Команда генерации:

```bash
python select_unique_geometries.py --threshold 0.05 --top 10
```

Результаты:

- `results_b6_unique.csv` - представители уникальных кластеров;
- `results_b6_unique_members.csv` - состав каждого кластера;
- `all_b6_unique.xyz` - XYZ всех уникальных представителей;
- `jobs_refined_unique/` - подготовленные B3LYP/def2-TZVP/Freq input-файлы для refinement.

`jobs_refined_unique/` игнорируется Git, потому что это рабочая расчетная директория.

## Визуальная сводка

<p align="center">
  <img src="assets/geometries/top_unique_geometries.svg" alt="Top unique B6 screening geometries" width="100%">
</p>

<p align="center">
  <img src="assets/plots/unique_screening_energy.svg" alt="Top unique screening energy ranking" width="100%">
</p>

## Таблица top уникальных представителей

| Unique rank | Source rank | Name | Family | Members | E, Hartree | Delta E, kcal/mol | min B-B, A | max B-B, A | max member dRMS, A |
|---:|---:|---|---|---:|---:|---:|---:|---:|---:|
| 1 | 1 | `random8_nn1.65` | `random` | 21 | -148.67777650 | 0.000 | 1.6333 | 2.6441 | 0.0008 |
| 2 | 22 | `random0_nn1.65` | `random` | 30 | -148.66139270 | 10.281 | 1.5712 | 4.0727 | 0.0048 |
| 3 | 52 | `tet_plus_two_nn1.90` | `tet_plus_two` | 1 | -148.65849399 | 12.100 | 1.5857 | 4.1274 | 0.0000 |
| 4 | 53 | `random4_nn1.65` | `random` | 8 | -148.62807972 | 31.185 | 1.5647 | 3.2099 | 0.0013 |
| 5 | 61 | `random7_nn1.80` | `random` | 3 | -148.61743002 | 37.868 | 1.5735 | 4.6801 | 0.0063 |
| 6 | 64 | `octahedron_nn1.80_pert1` | `octahedron` | 13 | -148.61120776 | 41.773 | 1.6729 | 2.5105 | 0.0021 |
| 7 | 77 | `octahedron_nn2.60` | `octahedron` | 6 | -148.58080434 | 60.851 | 1.6490 | 3.2597 | 0.0015 |
| 8 | 83 | `planar_triangle_nn1.80_pert1` | `planar_triangle` | 12 | -148.57988109 | 61.430 | 1.6337 | 3.4243 | 0.0014 |
| 9 | 95 | `planar_rhombus_nn2.60` | `planar_rhombus` | 5 | -148.54401318 | 83.938 | 1.6052 | 6.1530 | 0.0014 |
| 10 | 100 | `linear_nn2.20` | `linear` | 6 | -148.47064566 | 129.977 | 1.5604 | 7.5837 | 0.0048 |

## Что изменилось относительно top-5 строк

Старый подход `refine_top.py --top 5` брал первые пять строк из `results_b6.csv`. Все они принадлежали одной низкоэнергетической геометрической группе, поэтому refinement тратился на почти одинаковые структуры.

Новый подход выбирает представителей разных кластеров:

1. `random8_nn1.65` представляет самый низкоэнергетический компактный минимум и объединяет 21 screening-кандидат.
2. `random0_nn1.65` представляет вторую группу, которая начинается на `+10.281 kcal/mol`.
3. `tet_plus_two_nn1.90` является отдельным уникальным кандидатом на `+12.100 kcal/mol`.
4. Следующие представители покрывают более высокие семейства, включая octahedron, planar_triangle, planar_rhombus и linear.

Для следующего этапа нужно запускать:

```bash
./run_batch.sh jobs_refined_unique
python analyze_results.py --jobs-dir jobs_refined_unique \
  --out-csv results_b6_refined_unique.csv \
  --out-combined all_b6_refined_unique.xyz \
  --out-best best_b6_refined_unique.xyz
```

