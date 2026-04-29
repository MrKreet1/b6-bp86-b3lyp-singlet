#!/usr/bin/env python3
"""
Разбор результатов ORCA-расчётов B6 с ПРОВЕРКОЙ МНИМЫХ ЧАСТОТ.

Для каждой задачи:
  1. Проверяет нормальное завершение и сходимость оптимизации.
  2. Извлекает финальную энергию.
  3. Парсит все колебательные частоты.
  4. Классифицирует: MIN (все положительные), TS (1 мнимая),
     HIGHER_SADDLE (2+ мнимых).
  5. Сортирует ТОЛЬКО истинные минимумы по энергии.

На выходе даёт только структуры БЕЗ мнимых частот в топе.
"""

import argparse
import csv
import glob
import os
import re

HARTREE_TO_EV   = 27.211386245988
HARTREE_TO_KCAL = 627.5094740631

# Порог: колебательные моды ниже этого считаем «почти нулевыми»
# (трансл./вращательные остатки). Всё что реально > этого и отрицательное — мнимая.
IMAG_THRESHOLD_CM = 10.0  # см^-1

def parse_energy(out_path):
    with open(out_path, errors="ignore") as f:
        txt = f.read()
    m = re.findall(r"FINAL SINGLE POINT ENERGY\s+(-?\d+\.\d+)", txt)
    return float(m[-1]) if m else None

def parse_zpe(out_path):
    with open(out_path, errors="ignore") as f:
        txt = f.read()
    m = re.search(r"Zero point energy\s+\.\.\.\s+(-?\d+\.\d+)\s+Eh", txt)
    return float(m.group(1)) if m else None

def parse_gibbs(out_path):
    with open(out_path, errors="ignore") as f:
        txt = f.read()
    m = re.search(r"Final Gibbs free energy\s+\.\.\.\s+(-?\d+\.\d+)", txt)
    return float(m.group(1)) if m else None

def parse_frequencies(out_path):
    """
    Возвращает список всех колебательных частот в см^-1.
    ORCA печатает блок:
      VIBRATIONAL FREQUENCIES
      -----------------------
      Scaling factor ...
         0:         0.00 cm**-1
         1:         0.00 cm**-1
         ...
    """
    with open(out_path, errors="ignore") as f:
        txt = f.read()
    if "VIBRATIONAL FREQUENCIES" not in txt:
        return []
    # ORCA печатает пустую строку после "Scaling factor", поэтому остановка
    # на первом пустом разделителе пропускает саму таблицу частот.
    block = txt.split("VIBRATIONAL FREQUENCIES", 1)[1]
    block = block.split("NORMAL MODES", 1)[0]
    freqs = []
    for line in block.split("\n"):
        mm = re.match(r"\s*\d+:\s+(-?\d+\.\d+)\s+cm\*\*-1", line)
        if mm:
            freqs.append(float(mm.group(1)))
    return freqs

def classify_frequencies(freqs):
    """
    Для 6-атомной нелинейной молекулы 3N-6 = 12 реальных мод,
    ORCA выводит 18 частот (6 первых ~0 = transl+rot).
    Мнимые записываются как отрицательные числа.
    """
    if not freqs:
        return "NO_FREQ", 0
    # Считаем сколько частот отрицательные И по модулю больше порога
    imag = [f for f in freqs if f < -IMAG_THRESHOLD_CM]
    n_imag = len(imag)
    if n_imag == 0:
        return "MIN", 0
    elif n_imag == 1:
        return "TS", 1       # transition state (седло 1-го порядка)
    else:
        return "HIGHER_SADDLE", n_imag

def terminated_ok(out_path):
    with open(out_path, errors="ignore") as f:
        return "ORCA TERMINATED NORMALLY" in f.read()

def opt_converged(out_path):
    with open(out_path, errors="ignore") as f:
        txt = f.read()
    return "HURRAY" in txt or "THE OPTIMIZATION HAS CONVERGED" in txt

def read_xyz(path):
    with open(path) as f:
        lines = f.readlines()
    n = int(lines[0].strip())
    return n, lines[1].rstrip("\n"), [l.rstrip("\n") for l in lines[2:2+n]]

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--jobs-dir", default="jobs")
    p.add_argument("--top", type=int, default=15)
    p.add_argument("--out-csv", default="results_b6.csv")
    p.add_argument("--out-combined", default="all_minima_b6.xyz")
    p.add_argument("--out-best", default="best_b6.xyz")
    args = p.parse_args()

    job_dirs = sorted([d for d in glob.glob(os.path.join(args.jobs_dir, "*"))
                       if os.path.isdir(d)])
    if not job_dirs:
        raise SystemExit(f"Нет заданий в {args.jobs_dir}")

    rows = []
    for d in job_dirs:
        name = os.path.basename(d)
        out  = os.path.join(d, name + ".out")
        xyz  = os.path.join(d, name + ".xyz")

        r = dict(name=name, status="NO_OUT", energy=None, zpe=None,
                 gibbs=None, n_imag=None, lowest_freq=None,
                 fcls="-", xyz=None)

        if not os.path.isfile(out):
            rows.append(r); continue

        try:
            ended = terminated_ok(out)
            conv  = opt_converged(out)
            energy = parse_energy(out)
            zpe    = parse_zpe(out)
            gibbs  = parse_gibbs(out)
            freqs  = parse_frequencies(out)
            fcls, n_imag = classify_frequencies(freqs)
            real_freqs = [f for f in freqs if abs(f) > 1.0]
            lowest = min(real_freqs) if real_freqs else None
        except Exception as e:
            r["status"] = f"PARSE_ERR:{e}"; rows.append(r); continue

        r.update(energy=energy, zpe=zpe, gibbs=gibbs,
                 n_imag=n_imag, lowest_freq=lowest, fcls=fcls,
                 xyz=xyz if os.path.isfile(xyz) else None)

        if not ended:
            r["status"] = "CRASHED"
        elif not conv:
            r["status"] = "NOT_CONVERGED"
        elif energy is None:
            r["status"] = "NO_ENERGY"
        elif fcls == "NO_FREQ":
            r["status"] = "NO_FREQ"
        else:
            r["status"] = "OK"
        rows.append(r)

    # Истинные минимумы: OK + MIN
    true_mins = [r for r in rows if r["status"] == "OK" and r["fcls"] == "MIN"]
    true_mins.sort(key=lambda r: r["energy"])

    saddles   = [r for r in rows if r["status"] == "OK" and r["fcls"] != "MIN"]
    failed    = [r for r in rows if r["status"] != "OK"]

    if true_mins:
        e_min = true_mins[0]["energy"]
        g_values = [r["gibbs"] for r in true_mins if r["gibbs"] is not None]
        g_min = min(g_values) if g_values else None
        for r in true_mins:
            r["dE_eV"]   = (r["energy"] - e_min) * HARTREE_TO_EV
            r["dE_kcal"] = (r["energy"] - e_min) * HARTREE_TO_KCAL
            if r["gibbs"] is not None and g_min is not None:
                r["dG_kcal"] = (r["gibbs"] - g_min) * HARTREE_TO_KCAL
            else:
                r["dG_kcal"] = None

    # CSV
    with open(args.out_csv, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["rank", "name", "status", "classif", "n_imag",
                    "lowest_freq_cm", "E_hartree", "dE_eV", "dE_kcal",
                    "G_hartree", "dG_kcal"])
        for i, r in enumerate(true_mins, start=1):
            w.writerow([i, r["name"], r["status"], r["fcls"], r["n_imag"],
                        f"{r['lowest_freq']:.2f}" if r["lowest_freq"] is not None else "",
                        f"{r['energy']:.12f}",
                        f"{r['dE_eV']:.6f}", f"{r['dE_kcal']:.6f}",
                        f"{r['gibbs']:.8f}" if r["gibbs"] is not None else "",
                        f"{r['dG_kcal']:.6f}" if r.get("dG_kcal") is not None else ""])
        for r in saddles + failed:
            w.writerow(["-", r["name"], r["status"], r["fcls"],
                        r["n_imag"] if r["n_imag"] is not None else "",
                        f"{r['lowest_freq']:.2f}" if r["lowest_freq"] is not None else "",
                        f"{r['energy']:.8f}" if r["energy"] is not None else "",
                        "", "",
                        f"{r['gibbs']:.8f}" if r["gibbs"] is not None else "",
                        ""])

    # Mult-XYZ только истинных минимумов
    with open(args.out_combined, "w") as fout:
        for i, r in enumerate(true_mins, start=1):
            if not r["xyz"]: continue
            n, _, atoms = read_xyz(r["xyz"])
            fout.write(f"{n}\n")
            fout.write(f"rank={i} E={r['energy']:.8f} Eh "
                       f"dE={r['dE_kcal']:.3f} kcal/mol "
                       f"lowest_freq={r['lowest_freq']:.1f} cm-1 "
                       f"name={r['name']}\n")
            for a in atoms:
                fout.write(a + ("\n" if not a.endswith("\n") else ""))

    if true_mins and true_mins[0]["xyz"]:
        best = true_mins[0]
        n, _, atoms = read_xyz(best["xyz"])
        with open(args.out_best, "w") as f:
            f.write(f"{n}\n")
            f.write(f"B6 global minimum: {best['name']} "
                    f"E={best['energy']:.8f} Eh lowest_freq={best['lowest_freq']:.2f} cm-1\n")
            for a in atoms:
                f.write(a + ("\n" if not a.endswith("\n") else ""))

    # Сводка
    from collections import Counter
    print("\n=== СТАТИСТИКА ===")
    status_c = Counter(r["status"] for r in rows)
    for k, v in status_c.most_common():
        print(f"  {k:20s} {v}")
    print(f"\n  Истинных минимумов (MIN): {len(true_mins)}")
    fcls_c = Counter(r["fcls"] for r in rows if r["status"] == "OK")
    for k, v in fcls_c.most_common():
        print(f"    {k:15s} {v}")

    print(f"\n=== ТОП-{args.top} ИСТИННЫХ МИНИМУМОВ (без мнимых частот) ===")
    hdr = f"{'#':>3}  {'name':35s}  {'E (Ha)':>14s}  {'dE kcal':>8s}  {'νmin см⁻¹':>11s}"
    print(hdr); print("-" * len(hdr))
    for i, r in enumerate(true_mins[:args.top], start=1):
        print(f"{i:>3}  {r['name']:35s}  {r['energy']:>14.8f}  "
              f"{r['dE_kcal']:>8.3f}  {r['lowest_freq']:>11.2f}")

    if true_mins:
        print(f"\n✅ Лучший минимум БЕЗ мнимых частот: {true_mins[0]['name']}")
        print(f"   E = {true_mins[0]['energy']:.8f} Ha")
        print(f"   νmin = {true_mins[0]['lowest_freq']:.2f} см⁻¹ (должна быть > 0)")
        print(f"   Сохранён в: {args.out_best}")
    else:
        print("\n⚠️  Истинных минимумов не найдено! Все сошедшиеся структуры — седловые точки.")

    print(f"\nТаблица:       {args.out_csv}")
    print(f"Все минимумы:  {args.out_combined}")

if __name__ == "__main__":
    main()
