#!/usr/bin/env python3
"""
Генерация стартовых конфигураций кластера B6.

Включены все разумные топологии для 6-атомного кластера:
  - октаэдр (Oh)
  - пентагональная пирамида (C5v)
  - триангулярная бипирамида + 1 атом
  - планарный ромб с 2 атомами (D2h) — известный минимум B6 singlet
  - планарный треугольник
  - плоский шестиугольник (D6h)
  - тетраэдр + 2 атома
  - случайные конфигурации

Все базовые топологии берутся с МАЛЫМ возмущением, чтобы не сохранялась
искусственная симметрия при оптимизации (иначе оптимизатор может зависнуть
в седловой точке с мнимыми частотами).
"""

import os
import numpy as np
from itertools import product

OUT_DIR = "configs"

# ---------------------------------------------------------------------------
# Топологии (6 точек каждая)
# ---------------------------------------------------------------------------

def octahedron():
    """Правильный октаэдр — 6 вершин."""
    return np.array([
        [ 1, 0, 0], [-1, 0, 0],
        [ 0, 1, 0], [ 0,-1, 0],
        [ 0, 0, 1], [ 0, 0,-1],
    ], dtype=float)

def pentagonal_pyramid():
    """Пентагональная пирамида: 5 атомов в основании + 1 на вершине."""
    pts = []
    for i in range(5):
        a = 2 * np.pi * i / 5
        pts.append([np.cos(a), np.sin(a), 0.0])
    pts.append([0.0, 0.0, 1.0])
    return np.array(pts, dtype=float)

def trigonal_bipyramid_plus_one():
    """Тригональная бипирамида (5 атомов) + 1 атом сбоку."""
    pts = [
        [ 1.0,              0.0,           0.0],
        [-0.5,  np.sqrt(3)/2,                0.0],
        [-0.5, -np.sqrt(3)/2,                0.0],
        [ 0.0,              0.0,           1.2],
        [ 0.0,              0.0,          -1.2],
        [ 1.6,              0.0,           0.8],
    ]
    return np.array(pts, dtype=float)

def planar_rhombus_with_caps():
    """
    Планарный ромб (4 атома) с 2 атомами в той же плоскости по бокам.
    Это известный мотив D2h-минимума B6 в singlet-состоянии.
    """
    pts = [
        [ 0.0,  0.8, 0.0],   # верх ромба
        [ 0.0, -0.8, 0.0],   # низ ромба
        [ 0.9,  0.0, 0.0],   # правый угол ромба
        [-0.9,  0.0, 0.0],   # левый угол ромба
        [ 1.8,  0.0, 0.0],   # правый «крыло»
        [-1.8,  0.0, 0.0],   # левый «крыло»
    ]
    return np.array(pts, dtype=float)

def planar_triangle():
    """Два вложенных треугольника в одной плоскости."""
    pts = []
    for i in range(3):
        a = 2 * np.pi * i / 3
        pts.append([0.7 * np.cos(a), 0.7 * np.sin(a), 0.0])
    for i in range(3):
        a = 2 * np.pi * i / 3 + np.pi / 3
        pts.append([1.4 * np.cos(a), 1.4 * np.sin(a), 0.0])
    return np.array(pts, dtype=float)

def planar_hexagon():
    """Плоский правильный шестиугольник (D6h)."""
    pts = []
    for i in range(6):
        a = 2 * np.pi * i / 6
        pts.append([np.cos(a), np.sin(a), 0.0])
    return np.array(pts, dtype=float)

def tetrahedron_plus_two():
    """Тетраэдр (4) + 2 атома снаружи."""
    pts = [
        [ 1, 1, 1],
        [ 1,-1,-1],
        [-1, 1,-1],
        [-1,-1, 1],
        [ 2, 0, 0],
        [-2, 0, 0],
    ]
    return np.array(pts, dtype=float)

def linear_chain():
    """Линейная цепочка — заведомо неустойчива, но полезна как контроль."""
    return np.array([[i, 0, 0] for i in range(6)], dtype=float)

def random_blob(seed, min_sep=0.55):
    """Случайное облако внутри шара с ограничением минимального расстояния."""
    rng = np.random.default_rng(seed)
    pts = []
    tries = 0
    while len(pts) < 6 and tries < 10000:
        p = rng.uniform(-1, 1, 3)
        if np.linalg.norm(p) > 1:
            tries += 1; continue
        if all(np.linalg.norm(p - q) >= min_sep for q in pts):
            pts.append(p)
        tries += 1
    if len(pts) < 6:
        raise RuntimeError("random_blob: не удалось расставить атомы")
    return np.array(pts, dtype=float)

def perturb(coords, sigma, seed):
    """
    Случайное «шевеление» координат для разрушения высокой симметрии.
    Без этого оптимизатор может застрять в седловой точке с симметрией,
    что даёт мнимые частоты.
    """
    rng = np.random.default_rng(seed)
    return coords + rng.normal(0.0, sigma, coords.shape)

# ---------------------------------------------------------------------------
# Нормировка и запись
# ---------------------------------------------------------------------------

def min_pairwise(coords):
    d = np.inf
    n = len(coords)
    for i in range(n):
        for j in range(i + 1, n):
            v = np.linalg.norm(coords[i] - coords[j])
            if v < d: d = v
    return d

def normalize_nn(coords, target_nn):
    d = min_pairwise(coords)
    return coords * (target_nn / d)

def center(coords):
    return coords - coords.mean(axis=0)

def write_xyz(coords, path, comment=""):
    with open(path, "w") as f:
        f.write(f"6\n{comment}\n")
        for c in coords:
            f.write(f"B  {c[0]:14.8f}  {c[1]:14.8f}  {c[2]:14.8f}\n")

# ---------------------------------------------------------------------------
# Главная процедура
# ---------------------------------------------------------------------------

def main():
    os.makedirs(OUT_DIR, exist_ok=True)

    # Разумные масштабы для B6 (равновесное B-B ~1.55-1.75 Å)
    nn_scales = [1.55, 1.65, 1.75, 1.90, 2.20, 2.60]

    topologies = {
        "octahedron":           octahedron(),
        "pent_pyramid":         pentagonal_pyramid(),
        "trig_bipyr_plus1":     trigonal_bipyramid_plus_one(),
        "planar_rhombus":       planar_rhombus_with_caps(),
        "planar_triangle":      planar_triangle(),
        "planar_hexagon":       planar_hexagon(),
        "tet_plus_two":         tetrahedron_plus_two(),
        "linear":               linear_chain(),
    }

    records = []

    # 1) Все топологии × масштабы, с МАЛЫМ базовым возмущением
    #    чтобы сломать точную симметрию (иначе мнимые частоты в седле).
    for name, raw in topologies.items():
        raw = center(raw)
        for nn in nn_scales:
            base = normalize_nn(raw, nn)
            # Минимальное возмущение — ломает точную симметрию, не ломает топологию
            coords = perturb(base, sigma=0.02, seed=hash(name) & 0xFFFF)
            tag = f"{name}_nn{nn:.2f}"
            write_xyz(coords, os.path.join(OUT_DIR, tag + ".xyz"),
                     comment=f"{name} nn={nn:.2f}")
            records.append(tag)

    # 2) Сильно возмущённые копии для избранных топологий (разнообразие)
    perturb_sources = ["planar_rhombus", "octahedron", "pent_pyramid",
                       "trig_bipyr_plus1", "planar_triangle"]
    for name in perturb_sources:
        raw = center(topologies[name])
        for nn in [1.65, 1.80]:
            base = normalize_nn(raw, nn)
            for seed in range(4):
                coords = perturb(base, sigma=0.15, seed=seed + 100)
                tag = f"{name}_nn{nn:.2f}_pert{seed}"
                write_xyz(coords, os.path.join(OUT_DIR, tag + ".xyz"),
                         comment=f"{name} perturbed s={seed}")
                records.append(tag)

    # 3) Случайные конфигурации (широкий разведчик PES)
    for seed in range(10):
        raw = random_blob(seed)
        for nn in [1.65, 1.80]:
            coords = normalize_nn(center(raw), nn)
            tag = f"random{seed}_nn{nn:.2f}"
            write_xyz(coords, os.path.join(OUT_DIR, tag + ".xyz"),
                     comment=f"random seed={seed}")
            records.append(tag)

    with open(os.path.join(OUT_DIR, "INDEX.txt"), "w") as f:
        f.write("\n".join(records) + "\n")

    print(f"Сгенерировано конфигураций: {len(records)}")
    print(f"Файлы: ./{OUT_DIR}/*.xyz")

if __name__ == "__main__":
    main()
