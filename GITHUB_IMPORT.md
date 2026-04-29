# Подготовка проекта к импорту на GitHub

## Что уже подготовлено

- `README.md` описывает проект, методику, быстрый старт и ключевой результат.
- `index.html` дает визуальную главную страницу для GitHub Pages или локального просмотра.
- `report_b6.md` содержит подробный академический отчет.
- `TOP_GEOMETRIES.md` содержит отдельную сводку по лучшим геометриям.
- `TOP_UNIQUE_GEOMETRIES.md` содержит top уникальных screening-представителей для следующего refinement.
- `assets/` содержит SVG-графики, карточки геометрий и компактную таблицу top-структур.
- `.gitignore` исключает тяжелые ORCA-директории и временные файлы.
- `.gitattributes` нормализует окончания строк и помечает тяжелые расчетные выводы как generated/binary.
- `requirements.txt` фиксирует Python-зависимость для генерации стартовых геометрий.

## Рекомендуемый состав репозитория

В GitHub-репозиторий стоит добавить:

- исходные скрипты `*.py`;
- `run_batch.sh`;
- `configs/`;
- `README.md`;
- `index.html`;
- `report_b6.md`;
- `TOP_GEOMETRIES.md`;
- `TOP_UNIQUE_GEOMETRIES.md`;
- `assets/`;
- `results_b6.csv`;
- `results_b6_unique.csv`;
- `results_b6_unique_members.csv`;
- `all_b6_unique.xyz`;
- `results_b6_refined.csv`;
- `best_b6.xyz`;
- `best_b6_refined.xyz`;
- `all_b6.xyz`;
- `all_b6_refined.xyz`;
- `.gitignore`;
- `.gitattributes`;
- `requirements.txt`.

Не стоит добавлять обычным Git-коммитом:

- `jobs/`;
- `jobs_refined/`;
- `*.gbw`;
- `*.densities`;
- `*.tmp`;
- полные ORCA working directories.

Эти файлы занимают сотни мегабайт и являются производными расчетными артефактами. Если нужно сохранить raw data публично, лучше использовать GitHub Releases, Git LFS, Zenodo или архив с контрольной суммой.

## Команды для первого коммита

Выполнять из корня репозитория:

```bash
git status --short
git add .
git status --short
git commit -m "Add B6 DFT screening report and reproducible workflow"
```

После создания пустого репозитория на GitHub:

```bash
git branch -M main
git remote add origin https://github.com/<USER>/<REPO>.git
git push -u origin main
```

Если remote уже добавлен:

```bash
git remote -v
git push -u origin main
```

## Проверка перед публикацией

```bash
git status --short
git ls-files
```

В списке `git ls-files` не должно быть `jobs/`, `jobs_refined/`, `*.gbw`, `*.densities` и временных ORCA-файлов.

## Если Git сообщает про `index.lock`

Если команда `git add` или `git commit` завершается ошибкой вида `Unable to create .git/index.lock`, сначала закройте другие Git-клиенты или IDE, которые могут держать индекс. Затем проверьте, есть ли активный Git-процесс. Удалять `.git/index.lock` вручную стоит только если точно ясно, что Git сейчас не выполняется.
