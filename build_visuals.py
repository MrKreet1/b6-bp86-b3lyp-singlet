#!/usr/bin/env python3
"""Build SVG figures for the B6 GitHub landing page."""

from __future__ import annotations

import csv
import math
import re
from collections import Counter
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent
ASSETS = ROOT / "assets"
PLOTS = ASSETS / "plots"
GEOMETRIES = ASSETS / "geometries"
DATA = ASSETS / "data"


FAMILY_COLORS = {
    "random": "#7c3aed",
    "trig_bipyr_plus1": "#2563eb",
    "pent_pyramid": "#059669",
    "planar_triangle": "#f59e0b",
    "planar_rhombus": "#dc2626",
    "planar_hexagon": "#0891b2",
    "tet_plus_two": "#be123c",
    "octahedron": "#64748b",
    "linear": "#475569",
    "other": "#334155",
}


def family_of(name: str) -> str:
    name = re.sub(r"^rank\d+_", "", name)
    patterns = [
        "trig_bipyr_plus1",
        "pent_pyramid",
        "planar_triangle",
        "planar_rhombus",
        "planar_hexagon",
        "tet_plus_two",
        "octahedron",
        "linear",
    ]
    if name.startswith("random"):
        return "random"
    for pattern in patterns:
        if name.startswith(pattern):
            return pattern
    return "other"


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def fnum(value: str) -> float:
    return float(value) if value not in ("", None) else math.nan


def write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")


def svg_header(width: int, height: int) -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" '
        f'height="{height}" viewBox="0 0 {width} {height}" role="img">'
    )


def bar_chart(
    rows: list[dict[str, str]],
    value_key: str,
    title: str,
    subtitle: str,
    path: Path,
    value_suffix: str = "kcal/mol",
    max_hint: float | None = None,
) -> None:
    width, height = 980, 430
    left, right, top, bottom = 260, 50, 95, 70
    chart_w = width - left - right
    chart_h = height - top - bottom
    values = [fnum(r[value_key]) for r in rows]
    max_val = max(max(values), max_hint or 0.0)
    max_val = max(max_val, 0.001)
    row_h = chart_h / len(rows)
    colors = [FAMILY_COLORS.get(family_of(r["name"]), FAMILY_COLORS["other"]) for r in rows]

    out = [svg_header(width, height)]
    out.append('<rect width="100%" height="100%" rx="8" fill="#f8fafc"/>')
    out.append('<rect x="1" y="1" width="978" height="428" rx="8" fill="none" stroke="#dbe4ee"/>')
    out.append(f'<text x="32" y="42" font-size="24" font-weight="700" fill="#0f172a">{escape(title)}</text>')
    out.append(f'<text x="32" y="68" font-size="14" fill="#475569">{escape(subtitle)}</text>')

    for i in range(5):
        tick = max_val * i / 4
        x = left + chart_w * tick / max_val
        out.append(f'<line x1="{x:.1f}" y1="{top}" x2="{x:.1f}" y2="{height-bottom}" stroke="#e2e8f0"/>')
        out.append(
            f'<text x="{x:.1f}" y="{height-bottom+24}" font-size="12" fill="#64748b" '
            f'text-anchor="middle">{tick:.3f}</text>'
        )

    for idx, (row, value, color) in enumerate(zip(rows, values, colors), start=1):
        y = top + (idx - 1) * row_h + 8
        bar_w = chart_w * value / max_val
        fam = family_of(row["name"])
        label = row["name"]
        out.append(f'<text x="32" y="{y+18:.1f}" font-size="13" fill="#0f172a">{idx}. {escape(label)}</text>')
        out.append(f'<text x="32" y="{y+36:.1f}" font-size="11" fill="#64748b">{escape(fam)}</text>')
        out.append(f'<rect x="{left}" y="{y:.1f}" width="{chart_w}" height="{row_h-15:.1f}" rx="8" fill="#e2e8f0"/>')
        out.append(
            f'<rect x="{left}" y="{y:.1f}" width="{max(bar_w, 2):.1f}" height="{row_h-15:.1f}" '
            f'rx="8" fill="{color}"/>'
        )
        out.append(
            f'<text x="{left+chart_w+14}" y="{y+20:.1f}" font-size="13" fill="#0f172a">'
            f'{value:.6f} {escape(value_suffix)}</text>'
        )

    out.append('<text x="32" y="406" font-size="12" fill="#64748b">Family color encodes the starting geometry label.</text>')
    out.append("</svg>\n")
    write(path, "".join(out))


def screening_landscape(rows: list[dict[str, str]], path: Path, top_n: int = 40) -> None:
    rows = rows[:top_n]
    width, height = 1040, 480
    left, right, top, bottom = 70, 190, 85, 75
    chart_w = width - left - right
    chart_h = height - top - bottom
    max_y = max(fnum(r["dE_kcal"]) for r in rows) * 1.08

    def x(rank: int) -> float:
        return left + (rank - 1) * chart_w / (len(rows) - 1)

    def y(value: float) -> float:
        return top + chart_h - value * chart_h / max_y

    out = [svg_header(width, height)]
    out.append('<rect width="100%" height="100%" rx="8" fill="#fffdf7"/>')
    out.append('<rect x="1" y="1" width="1038" height="478" rx="8" fill="none" stroke="#e5dfd1"/>')
    out.append('<text x="32" y="42" font-size="24" font-weight="700" fill="#111827">Screening energy landscape</text>')
    out.append(
        '<text x="32" y="68" font-size="14" fill="#4b5563">Top 40 BP86/def2-SVP optimized structures; '
        'the jump after rank 21 separates the compact low-energy basin.</text>'
    )

    for i in range(5):
        tick = max_y * i / 4
        yy = y(tick)
        out.append(f'<line x1="{left}" y1="{yy:.1f}" x2="{left+chart_w}" y2="{yy:.1f}" stroke="#e7e5e4"/>')
        out.append(f'<text x="{left-14}" y="{yy+4:.1f}" font-size="12" fill="#6b7280" text-anchor="end">{tick:.1f}</text>')

    poly = []
    for row in rows:
        rank = int(row["rank"])
        poly.append(f'{x(rank):.1f},{y(fnum(row["dE_kcal"])):.1f}')
    out.append(f'<polyline points="{" ".join(poly)}" fill="none" stroke="#94a3b8" stroke-width="2"/>')

    for row in rows:
        rank = int(row["rank"])
        value = fnum(row["dE_kcal"])
        fam = family_of(row["name"])
        color = FAMILY_COLORS.get(fam, FAMILY_COLORS["other"])
        out.append(
            f'<circle cx="{x(rank):.1f}" cy="{y(value):.1f}" r="5.5" fill="{color}" '
            f'stroke="#ffffff" stroke-width="1.5"><title>#{rank} {escape(row["name"])}: {value:.3f} kcal/mol</title></circle>'
        )

    out.append(f'<line x1="{left}" y1="{top+chart_h}" x2="{left+chart_w}" y2="{top+chart_h}" stroke="#9ca3af"/>')
    out.append(f'<line x1="{left}" y1="{top}" x2="{left}" y2="{top+chart_h}" stroke="#9ca3af"/>')
    out.append(f'<text x="{left+chart_w/2:.1f}" y="{height-24}" font-size="13" fill="#374151" text-anchor="middle">rank in screening table</text>')
    out.append(f'<text x="20" y="{top+chart_h/2:.1f}" font-size="13" fill="#374151" transform="rotate(-90 20 {top+chart_h/2:.1f})" text-anchor="middle">Delta E, kcal/mol</text>')

    legend_x, legend_y = width - right + 35, 105
    for i, fam in enumerate(["random", "trig_bipyr_plus1", "pent_pyramid", "planar_triangle", "planar_rhombus", "tet_plus_two", "planar_hexagon"]):
        yy = legend_y + i * 28
        out.append(f'<circle cx="{legend_x}" cy="{yy}" r="6" fill="{FAMILY_COLORS[fam]}"/>')
        out.append(f'<text x="{legend_x+16}" y="{yy+4}" font-size="12" fill="#374151">{escape(fam)}</text>')

    out.append("</svg>\n")
    write(path, "".join(out))


def family_distribution(rows: list[dict[str, str]], path: Path, top_n: int = 40) -> None:
    top_rows = rows[:top_n]
    counts = Counter(family_of(r["name"]) for r in top_rows)
    items = sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))
    width, height = 760, 390
    cx, cy, radius = 210, 205, 118
    total = sum(counts.values())
    start = -math.pi / 2
    out = [svg_header(width, height)]
    out.append('<rect width="100%" height="100%" rx="8" fill="#f8fafc"/>')
    out.append('<rect x="1" y="1" width="758" height="388" rx="8" fill="none" stroke="#dbe4ee"/>')
    out.append('<text x="32" y="42" font-size="22" font-weight="700" fill="#0f172a">Geometry families in screening top 40</text>')
    out.append('<text x="32" y="68" font-size="13" fill="#475569">Count by starting-geometry family label.</text>')

    for fam, count in items:
        angle = 2 * math.pi * count / total
        end = start + angle
        x1, y1 = cx + radius * math.cos(start), cy + radius * math.sin(start)
        x2, y2 = cx + radius * math.cos(end), cy + radius * math.sin(end)
        large = 1 if angle > math.pi else 0
        color = FAMILY_COLORS.get(fam, FAMILY_COLORS["other"])
        out.append(
            f'<path d="M {cx} {cy} L {x1:.1f} {y1:.1f} A {radius} {radius} 0 {large} 1 {x2:.1f} {y2:.1f} Z" '
            f'fill="{color}" stroke="#ffffff" stroke-width="2"/>'
        )
        start = end

    out.append(f'<circle cx="{cx}" cy="{cy}" r="58" fill="#f8fafc"/>')
    out.append(f'<text x="{cx}" y="{cy-4}" font-size="24" font-weight="700" text-anchor="middle" fill="#0f172a">{total}</text>')
    out.append(f'<text x="{cx}" y="{cy+18}" font-size="12" text-anchor="middle" fill="#64748b">top structures</text>')

    lx, ly = 410, 112
    for i, (fam, count) in enumerate(items):
        yy = ly + i * 30
        color = FAMILY_COLORS.get(fam, FAMILY_COLORS["other"])
        out.append(f'<rect x="{lx}" y="{yy-12}" width="14" height="14" rx="3" fill="{color}"/>')
        out.append(f'<text x="{lx+24}" y="{yy}" font-size="13" fill="#0f172a">{escape(fam)}</text>')
        out.append(f'<text x="{width-56}" y="{yy}" font-size="13" fill="#0f172a" text-anchor="end">{count}</text>')

    out.append("</svg>\n")
    write(path, "".join(out))


def parse_xyz(path: Path) -> list[dict[str, object]]:
    lines = path.read_text(encoding="utf-8").splitlines()
    idx = 0
    structures = []
    while idx < len(lines):
        if not lines[idx].strip():
            idx += 1
            continue
        n = int(lines[idx].strip())
        comment = lines[idx + 1].strip()
        atoms = []
        for line in lines[idx + 2 : idx + 2 + n]:
            parts = line.split()
            atoms.append((parts[0], float(parts[1]), float(parts[2]), float(parts[3])))
        name_match = re.search(r"name=([^\s]+)", comment)
        rank_match = re.search(r"rank=(\d+)", comment)
        structures.append(
            {
                "rank": int(rank_match.group(1)) if rank_match else len(structures) + 1,
                "name": name_match.group(1) if name_match else f"structure_{len(structures)+1}",
                "comment": comment,
                "atoms": atoms,
            }
        )
        idx += n + 2
    return structures


def project_atoms(atoms: list[tuple[str, float, float, float]], x0: float, y0: float, box: float) -> list[dict[str, float]]:
    projected = []
    ca, sa = math.cos(math.radians(34)), math.sin(math.radians(34))
    for _, x, y, z in atoms:
        xp = x * ca + z * sa * 0.65
        yp = y * 0.92 - z * ca * 0.35
        projected.append({"x": xp, "y": yp, "z": z})
    min_x, max_x = min(p["x"] for p in projected), max(p["x"] for p in projected)
    min_y, max_y = min(p["y"] for p in projected), max(p["y"] for p in projected)
    span = max(max_x - min_x, max_y - min_y, 1e-6)
    scale = box * 0.72 / span
    cx, cy = (min_x + max_x) / 2, (min_y + max_y) / 2
    for p in projected:
        p["sx"] = x0 + box / 2 + (p["x"] - cx) * scale
        p["sy"] = y0 + box / 2 + (p["y"] - cy) * scale
    return projected


def distance(a: tuple[str, float, float, float], b: tuple[str, float, float, float]) -> float:
    return math.sqrt((a[1] - b[1]) ** 2 + (a[2] - b[2]) ** 2 + (a[3] - b[3]) ** 2)


def geometry_cards(structures: list[dict[str, object]], refined_rows: list[dict[str, str]], path: Path) -> None:
    row_by_name = {r["name"]: r for r in refined_rows}
    width, height = 1260, 360
    card_w, card_h = 232, 292
    gap = 18
    start_x, start_y = 28, 42
    out = [svg_header(width, height)]
    out.append('<rect width="100%" height="100%" rx="8" fill="#f8fafc"/>')
    out.append('<text x="32" y="30" font-size="20" font-weight="700" fill="#0f172a">Top refined B6 geometries</text>')
    for i, structure in enumerate(structures):
        x = start_x + i * (card_w + gap)
        y = start_y
        name = str(structure["name"])
        atoms = structure["atoms"]  # type: ignore[assignment]
        row = row_by_name.get(name, {})
        fam = family_of(name)
        color = FAMILY_COLORS.get(fam, FAMILY_COLORS["other"])
        out.append(f'<rect x="{x}" y="{y}" width="{card_w}" height="{card_h}" rx="8" fill="#ffffff" stroke="#dbe4ee"/>')
        out.append(f'<rect x="{x}" y="{y}" width="{card_w}" height="6" rx="3" fill="{color}"/>')
        out.append(f'<text x="{x+16}" y="{y+32}" font-size="17" font-weight="700" fill="#0f172a">#{structure["rank"]}</text>')
        out.append(f'<text x="{x+48}" y="{y+32}" font-size="12" fill="#475569">{escape(fam)}</text>')
        out.append(
            f'<text x="{x+16}" y="{y+54}" font-size="11" fill="#334155">'
            f'{escape(name[:34])}</text>'
        )
        box_x, box_y, box = x + 18, y + 70, card_w - 36
        projected = project_atoms(atoms, box_x, box_y, box)  # type: ignore[arg-type]
        out.append(f'<rect x="{box_x}" y="{box_y}" width="{box}" height="{box}" rx="8" fill="#f8fafc" stroke="#e2e8f0"/>')

        for a_idx in range(len(atoms)):  # type: ignore[arg-type]
            for b_idx in range(a_idx + 1, len(atoms)):  # type: ignore[arg-type]
                if distance(atoms[a_idx], atoms[b_idx]) <= 1.76:  # type: ignore[index]
                    pa, pb = projected[a_idx], projected[b_idx]
                    out.append(
                        f'<line x1="{pa["sx"]:.1f}" y1="{pa["sy"]:.1f}" x2="{pb["sx"]:.1f}" y2="{pb["sy"]:.1f}" '
                        f'stroke="#94a3b8" stroke-width="4" stroke-linecap="round"/>'
                    )

        z_vals = [p["z"] for p in projected]
        z_min, z_max = min(z_vals), max(z_vals)
        z_span = max(z_max - z_min, 1e-6)
        for p in sorted(projected, key=lambda item: item["z"]):
            depth = (p["z"] - z_min) / z_span
            r = 10 + 3 * depth
            out.append(f'<circle cx="{p["sx"]:.1f}" cy="{p["sy"]:.1f}" r="{r:.1f}" fill="#fbbf24" stroke="#92400e" stroke-width="2"/>')
            out.append(f'<circle cx="{p["sx"]-3:.1f}" cy="{p["sy"]-3:.1f}" r="{max(r*0.25, 2):.1f}" fill="#fde68a" opacity="0.9"/>')

        d_e = row.get("dE_kcal", "")
        nu = row.get("lowest_freq_cm", "")
        out.append(f'<text x="{x+16}" y="{y+card_h-42}" font-size="12" fill="#475569">Delta E: {escape(d_e)} kcal/mol</text>')
        out.append(f'<text x="{x+16}" y="{y+card_h-22}" font-size="12" fill="#475569">nu min: {escape(nu)} cm^-1</text>')
    out.append("</svg>\n")
    write(path, "".join(out))


def unique_geometry_cards(structures: list[dict[str, object]], unique_rows: list[dict[str, str]], path: Path) -> None:
    row_by_name = {r["name"]: r for r in unique_rows}
    width, height = 1260, 690
    card_w, card_h = 232, 292
    gap_x, gap_y = 18, 26
    start_x, start_y = 28, 42
    out = [svg_header(width, height)]
    out.append('<rect width="100%" height="100%" rx="8" fill="#f8fafc"/>')
    out.append('<text x="32" y="30" font-size="20" font-weight="700" fill="#0f172a">Top unique B6 screening geometries</text>')
    for i, structure in enumerate(structures[:10]):
        col = i % 5
        row_idx = i // 5
        x = start_x + col * (card_w + gap_x)
        y = start_y + row_idx * (card_h + gap_y)
        name = str(structure["name"])
        atoms = structure["atoms"]  # type: ignore[assignment]
        row = row_by_name.get(name, {})
        fam = row.get("family", family_of(name))
        color = FAMILY_COLORS.get(fam, FAMILY_COLORS["other"])
        out.append(f'<rect x="{x}" y="{y}" width="{card_w}" height="{card_h}" rx="8" fill="#ffffff" stroke="#dbe4ee"/>')
        out.append(f'<rect x="{x}" y="{y}" width="{card_w}" height="6" rx="3" fill="{color}"/>')
        out.append(f'<text x="{x+16}" y="{y+32}" font-size="17" font-weight="700" fill="#0f172a">#{structure["rank"]}</text>')
        out.append(f'<text x="{x+48}" y="{y+32}" font-size="12" fill="#475569">{escape(fam)}</text>')
        out.append(f'<text x="{x+16}" y="{y+54}" font-size="11" fill="#334155">{escape(name[:34])}</text>')
        box_x, box_y, box = x + 18, y + 70, card_w - 36
        projected = project_atoms(atoms, box_x, box_y, box)  # type: ignore[arg-type]
        out.append(f'<rect x="{box_x}" y="{box_y}" width="{box}" height="{box}" rx="8" fill="#f8fafc" stroke="#e2e8f0"/>')
        for a_idx in range(len(atoms)):  # type: ignore[arg-type]
            for b_idx in range(a_idx + 1, len(atoms)):  # type: ignore[arg-type]
                if distance(atoms[a_idx], atoms[b_idx]) <= 1.82:  # type: ignore[index]
                    pa, pb = projected[a_idx], projected[b_idx]
                    out.append(
                        f'<line x1="{pa["sx"]:.1f}" y1="{pa["sy"]:.1f}" x2="{pb["sx"]:.1f}" y2="{pb["sy"]:.1f}" '
                        f'stroke="#94a3b8" stroke-width="4" stroke-linecap="round"/>'
                    )
        z_vals = [p["z"] for p in projected]
        z_min, z_max = min(z_vals), max(z_vals)
        z_span = max(z_max - z_min, 1e-6)
        for p in sorted(projected, key=lambda item: item["z"]):
            depth = (p["z"] - z_min) / z_span
            r = 10 + 3 * depth
            out.append(f'<circle cx="{p["sx"]:.1f}" cy="{p["sy"]:.1f}" r="{r:.1f}" fill="#fbbf24" stroke="#92400e" stroke-width="2"/>')
            out.append(f'<circle cx="{p["sx"]-3:.1f}" cy="{p["sy"]-3:.1f}" r="{max(r*0.25, 2):.1f}" fill="#fde68a" opacity="0.9"/>')
        d_e = row.get("dE_kcal", "")
        members = row.get("members", "")
        out.append(f'<text x="{x+16}" y="{y+card_h-42}" font-size="12" fill="#475569">Delta E: {escape(d_e)} kcal/mol</text>')
        out.append(f'<text x="{x+16}" y="{y+card_h-22}" font-size="12" fill="#475569">cluster members: {escape(members)}</text>')
    out.append("</svg>\n")
    write(path, "".join(out))


def write_top_data(refined_rows: list[dict[str, str]]) -> None:
    path = DATA / "top_geometries.csv"
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as handle:
        fields = ["rank", "name", "family", "E_hartree", "dE_kcal", "G_hartree", "dG_kcal", "lowest_freq_cm", "n_imag"]
        writer = csv.DictWriter(handle, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        for row in refined_rows:
            writer.writerow(
                {
                    "rank": row["rank"],
                    "name": row["name"],
                    "family": family_of(row["name"]),
                    "E_hartree": row["E_hartree"],
                    "dE_kcal": row["dE_kcal"],
                    "G_hartree": row["G_hartree"],
                    "dG_kcal": row["dG_kcal"],
                    "lowest_freq_cm": row["lowest_freq_cm"],
                    "n_imag": row["n_imag"],
                }
            )


def main() -> None:
    refined = read_csv(ROOT / "results_b6_refined.csv")
    screening = read_csv(ROOT / "results_b6.csv")
    screening_ok = [r for r in screening if r["status"] == "OK"]
    structures = parse_xyz(ROOT / "all_b6_refined.xyz")

    bar_chart(
        refined,
        "dE_kcal",
        "Refined electronic-energy ranking",
        "B3LYP/def2-TZVP/D3BJ; all five candidates are frequency-verified minima.",
        PLOTS / "refined_energy.svg",
        max_hint=0.001,
    )
    bar_chart(
        refined,
        "dG_kcal",
        "Refined Gibbs free-energy ranking",
        "Delta G is referenced to the lowest G among the five refined candidates.",
        PLOTS / "refined_gibbs.svg",
        max_hint=1.0,
    )
    screening_landscape(screening_ok, PLOTS / "screening_landscape.svg")
    family_distribution(screening_ok, PLOTS / "screening_families.svg")
    geometry_cards(structures, refined, GEOMETRIES / "top_geometries.svg")
    write_top_data(refined)

    unique_csv = ROOT / "results_b6_unique.csv"
    unique_xyz = ROOT / "all_b6_unique.xyz"
    if unique_csv.is_file() and unique_xyz.is_file():
        unique_rows = read_csv(unique_csv)
        unique_structures = parse_xyz(unique_xyz)
        bar_chart(
            unique_rows,
            "dE_kcal",
            "Top unique screening geometries",
            "Representatives selected by sorted B-B distance-vector RMSD <= 0.05 A.",
            PLOTS / "unique_screening_energy.svg",
            max_hint=130.0,
        )
        unique_geometry_cards(unique_structures, unique_rows, GEOMETRIES / "top_unique_geometries.svg")


if __name__ == "__main__":
    main()
