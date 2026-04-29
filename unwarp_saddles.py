#!/usr/bin/env python3
"""
Перезапуск структур, у которых нашлась мнимая частота.

Алгоритм: из .hess-файла ORCA читает собственный вектор мнимой моды,
смещает атомы вдоль него на +/- dR, и создаёт два новых inputs для
повторной оптимизации. Один из двух смещений сведёт в истинный минимум.

Использование:
    python3 unwarp_saddles.py --jobs-dir jobs --out-dir jobs_unwarp
Затем:
    ./run_batch.sh jobs_unwarp
    python3 analyze_results.py --jobs-dir jobs_unwarp
"""

import argparse
import glob
import os
import re
import shutil

INPUT_TEMPLATE = """! B3LYP def2-TZVP def2/J RIJCOSX TightOpt Freq VeryTightSCF DefGrid3 D3BJ
! SlowConv

%pal nprocs {nprocs} end
%maxcore {maxcore}

%geom
  MaxIter 500
end

* xyz {charge} {mult}
{xyz_block}*
"""

def parse_frequencies_and_modes(out_path):
    """
    Возвращает (freqs, modes) где modes[i] это вектор 3N
    нормальной моды i в порядке ORCA.
    ORCA пишет блок NORMAL MODES после VIBRATIONAL FREQUENCIES.
    """
    with open(out_path, errors="ignore") as f:
        txt = f.read()

    # Частоты
    m = re.search(r"VIBRATIONAL FREQUENCIES\s*\n[-\s]+\n(.*?)\n\s*\n",
                  txt, re.DOTALL)
    if not m:
        return None, None
    freqs = []
    for line in m.group(1).split("\n"):
        mm = re.match(r"\s*\d+:\s+(-?\d+\.\d+)\s+cm\*\*-1", line)
        if mm: freqs.append(float(mm.group(1)))

    # Нормальные моды (блок NORMAL MODES)
    nm = re.search(r"NORMAL MODES\s*\n[-\s]+\n.*?\n\s*\n(.*?)\n\s*\n-{3,}",
                   txt, re.DOTALL)
    if not nm:
        # Попробуем менее строгий поиск до "-----" или "IR SPECTRUM"
        idx = txt.find("NORMAL MODES")
        end = txt.find("IR SPECTRUM", idx) if idx >= 0 else -1
        if idx < 0 or end < 0: return freqs, None
        nm_block = txt[idx:end]
    else:
        nm_block = nm.group(1)

    # В ORCA нормальные моды печатаются в столбцах по 6 мод на блок
    # Формат строки: "   0       0.0   0.0   0.0   ..."
    # первый столбец - номер компоненты (0..3N-1), далее значения по модам
    nmodes = len(freqs)
    if nmodes == 0: return freqs, None
    mode_matrix = [[0.0]*nmodes for _ in range(nmodes)]  # [component][mode]

    # Найти блоки — каждый начинается со строки заголовка с номерами мод
    # например "                  0          1          2          3          4          5"
    blocks = re.split(r"\n(?=\s*\d+\s+\d+\s+\d+\s+\d+\s+\d+\s+\d+\s*\n)", nm_block)
    current_cols = None
    for block in blocks:
        lines = block.strip("\n").split("\n")
        if not lines: continue
        hdr = lines[0].split()
        try:
            cols = [int(x) for x in hdr]
        except ValueError:
            # это не заголовок блока мод, пропускаем
            continue
        for line in lines[1:]:
            parts = line.split()
            if len(parts) < 2: continue
            try:
                row_idx = int(parts[0])
                vals = [float(x) for x in parts[1:1+len(cols)]]
            except ValueError:
                continue
            if row_idx >= nmodes: continue
            for c, v in zip(cols, vals):
                if c < nmodes:
                    mode_matrix[row_idx][c] = v

    # Переставим: modes[mode_index] = вектор 3N компонент
    modes = []
    for m_idx in range(nmodes):
        vec = [mode_matrix[i][m_idx] for i in range(nmodes)]
        modes.append(vec)
    return freqs, modes

def read_xyz(path):
    with open(path) as f:
        lines = f.readlines()
    n = int(lines[0].strip())
    atoms = []
    for line in lines[2:2+n]:
        p = line.split()
        atoms.append((p[0], float(p[1]), float(p[2]), float(p[3])))
    return atoms

def write_input(atoms, out_dir, name, charge, mult, nprocs, maxcore):
    os.makedirs(out_dir, exist_ok=True)
    job_dir = os.path.join(out_dir, name)
    os.makedirs(job_dir, exist_ok=True)
    xyz_block = ""
    for (el, x, y, z) in atoms:
        xyz_block += f"{el}  {x:14.8f}  {y:14.8f}  {z:14.8f}\n"
    content = INPUT_TEMPLATE.format(
        nprocs=nprocs, maxcore=maxcore,
        charge=charge, mult=mult, xyz_block=xyz_block,
    )
    with open(os.path.join(job_dir, name + ".inp"), "w") as f:
        f.write(content)

def terminated_ok(out_path):
    with open(out_path, errors="ignore") as f:
        return "ORCA TERMINATED NORMALLY" in f.read()

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--jobs-dir", default="jobs")
    p.add_argument("--out-dir", default="jobs_unwarp")
    p.add_argument("--dR", type=float, default=0.2,
                   help="Смещение вдоль мнимой моды (Å)")
    p.add_argument("--charge", type=int, default=0)
    p.add_argument("--mult", type=int, default=1)
    p.add_argument("--nprocs", type=int, default=8)
    p.add_argument("--maxcore", type=int, default=2500)
    p.add_argument("--imag-thr", type=float, default=10.0,
                   help="Порог мнимой частоты в см^-1")
    args = p.parse_args()

    job_dirs = sorted([d for d in glob.glob(os.path.join(args.jobs_dir, "*"))
                       if os.path.isdir(d)])

    n_created = 0
    for d in job_dirs:
        name = os.path.basename(d)
        out  = os.path.join(d, name + ".out")
        xyz  = os.path.join(d, name + ".xyz")
        if not (os.path.isfile(out) and os.path.isfile(xyz)): continue
        if not terminated_ok(out): continue

        freqs, modes = parse_frequencies_and_modes(out)
        if not freqs or not modes: continue

        # Индексы мнимых частот (среди реальных мод, не transl/rot)
        imag_indices = [i for i, f in enumerate(freqs) if f < -args.imag_thr]
        if not imag_indices: continue

        atoms = read_xyz(xyz)
        natoms = len(atoms)
        for m_idx in imag_indices:
            mode = modes[m_idx]
            if len(mode) != 3 * natoms:
                print(f"[WARN] {name}: размер моды ({len(mode)}) != 3N ({3*natoms}), пропуск")
                continue

            # Нормируем моду
            import math
            norm = math.sqrt(sum(x*x for x in mode))
            if norm < 1e-8: continue
            unit = [x/norm for x in mode]

            for sign, tag in [(+1, "plus"), (-1, "minus")]:
                new_atoms = []
                for i, (el, x, y, z) in enumerate(atoms):
                    dx = sign * args.dR * unit[3*i+0]
                    dy = sign * args.dR * unit[3*i+1]
                    dz = sign * args.dR * unit[3*i+2]
                    new_atoms.append((el, x+dx, y+dy, z+dz))
                new_name = f"{name}_imag{m_idx}_{tag}"
                write_input(new_atoms, args.out_dir, new_name,
                           args.charge, args.mult, args.nprocs, args.maxcore)
                n_created += 1

    print(f"Создано {n_created} новых inputs в {args.out_dir}/")
    print(f"Запуск: ./run_batch.sh {args.out_dir}")

if __name__ == "__main__":
    main()
