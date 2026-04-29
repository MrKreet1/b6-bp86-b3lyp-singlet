#!/usr/bin/env python3
"""Select top unique B6 geometries from screening results and prepare refinement inputs.

Uniqueness is estimated with the RMSD between sorted B-B pair-distance vectors.
This descriptor is invariant to translation, rotation, and atom ordering, which is
enough for de-duplicating small single-element clusters before expensive refinement.
"""

from __future__ import annotations

import argparse
import csv
import math
import os
import re
from pathlib import Path

HARTREE_TO_EV = 27.211386245988
HARTREE_TO_KCAL = 627.5094740631

REFINE_TEMPLATE = """! B3LYP def2-TZVP def2/J RIJCOSX TightOpt Freq VeryTightSCF DefGrid3 D3BJ
! SlowConv

%pal nprocs {nprocs} end
%maxcore {maxcore}

%scf
  MaxIter 500
end

%geom
  MaxIter 500
end

* xyz {charge} {mult}
{xyz_block}*
"""


def family_of(name: str) -> str:
    name = re.sub(r"^unique\d+_", "", name)
    name = re.sub(r"^rank\d+_", "", name)
    families = [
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
    for family in families:
        if name.startswith(family):
            return family
    return "other"


def read_screening(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    ok = [row for row in rows if row["status"] == "OK"]
    ok.sort(key=lambda row: float(row["E_hartree"]))
    return ok


def read_xyz(path: Path) -> tuple[int, str, list[tuple[str, float, float, float]]]:
    lines = path.read_text(encoding="utf-8").splitlines()
    n = int(lines[0].strip())
    comment = lines[1].strip() if len(lines) > 1 else ""
    atoms = []
    for line in lines[2 : 2 + n]:
        parts = line.split()
        atoms.append((parts[0], float(parts[1]), float(parts[2]), float(parts[3])))
    return n, comment, atoms


def xyz_body(atoms: list[tuple[str, float, float, float]]) -> str:
    return "".join(f"{sym:2s} {x:18.12f} {y:18.12f} {z:18.12f}\n" for sym, x, y, z in atoms)


def pair_descriptor(atoms: list[tuple[str, float, float, float]]) -> list[float]:
    distances = []
    for i in range(len(atoms)):
        for j in range(i + 1, len(atoms)):
            _, xi, yi, zi = atoms[i]
            _, xj, yj, zj = atoms[j]
            distances.append(math.sqrt((xi - xj) ** 2 + (yi - yj) ** 2 + (zi - zj) ** 2))
    return sorted(distances)


def descriptor_rmsd(a: list[float], b: list[float]) -> float:
    return math.sqrt(sum((x - y) ** 2 for x, y in zip(a, b)) / len(a))


def min_pair_distance(atoms: list[tuple[str, float, float, float]]) -> float:
    return min(pair_descriptor(atoms))


def max_pair_distance(atoms: list[tuple[str, float, float, float]]) -> float:
    return max(pair_descriptor(atoms))


def cluster_rows(rows: list[dict[str, str]], jobs_dir: Path, threshold: float) -> list[dict[str, object]]:
    clusters: list[dict[str, object]] = []
    for row in rows:
        name = row["name"]
        xyz_path = jobs_dir / name / f"{name}.xyz"
        if not xyz_path.is_file():
            continue
        _, _, atoms = read_xyz(xyz_path)
        descriptor = pair_descriptor(atoms)
        record = {
            "row": row,
            "atoms": atoms,
            "descriptor": descriptor,
            "xyz_path": xyz_path,
        }

        chosen = None
        chosen_drms = None
        for cluster in clusters:
            rep = cluster["representative"]  # type: ignore[index]
            drms = descriptor_rmsd(descriptor, rep["descriptor"])  # type: ignore[index]
            if drms <= threshold:
                chosen = cluster
                chosen_drms = drms
                break

        if chosen is None:
            clusters.append(
                {
                    "representative": record,
                    "members": [record],
                    "max_member_drms": 0.0,
                }
            )
        else:
            chosen["members"].append(record)  # type: ignore[index,union-attr]
            chosen["max_member_drms"] = max(float(chosen["max_member_drms"]), float(chosen_drms))  # type: ignore[index]

    return clusters


def write_unique_csv(clusters: list[dict[str, object]], out_csv: Path) -> None:
    reps = [cluster["representative"] for cluster in clusters]
    e0 = float(reps[0]["row"]["E_hartree"]) if reps else 0.0  # type: ignore[index]
    fields = [
        "unique_rank",
        "source_rank",
        "name",
        "family",
        "members",
        "E_hartree",
        "dE_eV",
        "dE_kcal",
        "min_BB_A",
        "max_BB_A",
        "max_member_drms_A",
    ]
    with out_csv.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        for idx, cluster in enumerate(clusters, start=1):
            rep = cluster["representative"]  # type: ignore[index]
            row = rep["row"]  # type: ignore[index]
            atoms = rep["atoms"]  # type: ignore[index]
            energy = float(row["E_hartree"])
            writer.writerow(
                {
                    "unique_rank": idx,
                    "source_rank": row["rank"],
                    "name": row["name"],
                    "family": family_of(row["name"]),
                    "members": len(cluster["members"]),  # type: ignore[arg-type]
                    "E_hartree": f"{energy:.8f}",
                    "dE_eV": f"{(energy - e0) * HARTREE_TO_EV:.4f}",
                    "dE_kcal": f"{(energy - e0) * HARTREE_TO_KCAL:.3f}",
                    "min_BB_A": f"{min_pair_distance(atoms):.4f}",
                    "max_BB_A": f"{max_pair_distance(atoms):.4f}",
                    "max_member_drms_A": f"{float(cluster['max_member_drms']):.4f}",
                }
            )


def write_unique_xyz(clusters: list[dict[str, object]], out_xyz: Path) -> None:
    with out_xyz.open("w", encoding="utf-8", newline="\n") as handle:
        for idx, cluster in enumerate(clusters, start=1):
            rep = cluster["representative"]  # type: ignore[index]
            row = rep["row"]  # type: ignore[index]
            atoms = rep["atoms"]  # type: ignore[index]
            handle.write(f"{len(atoms)}\n")
            handle.write(
                f"unique_rank={idx} source_rank={row['rank']} "
                f"E={float(row['E_hartree']):.8f} Eh dE={float(row['dE_kcal']):.3f} kcal/mol "
                f"members={len(cluster['members'])} name={row['name']}\n"
            )
            for sym, x, y, z in atoms:
                handle.write(f"{sym:2s} {x:18.12f} {y:18.12f} {z:18.12f}\n")


def write_member_report(clusters: list[dict[str, object]], out_csv: Path) -> None:
    fields = ["unique_rank", "member_rank", "name", "family", "E_hartree", "dE_kcal"]
    with out_csv.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        for idx, cluster in enumerate(clusters, start=1):
            members = cluster["members"]  # type: ignore[index]
            for member in members:
                row = member["row"]
                writer.writerow(
                    {
                        "unique_rank": idx,
                        "member_rank": row["rank"],
                        "name": row["name"],
                        "family": family_of(row["name"]),
                        "E_hartree": row["E_hartree"],
                        "dE_kcal": row["dE_kcal"],
                    }
                )


def prepare_refinement_inputs(
    clusters: list[dict[str, object]],
    out_dir: Path,
    charge: int,
    mult: int,
    nprocs: int,
    maxcore: int,
) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    for idx, cluster in enumerate(clusters, start=1):
        rep = cluster["representative"]  # type: ignore[index]
        row = rep["row"]  # type: ignore[index]
        atoms = rep["atoms"]  # type: ignore[index]
        new_name = f"unique{idx:02d}_{row['name']}"
        job_dir = out_dir / new_name
        job_dir.mkdir(parents=True, exist_ok=True)
        inp = REFINE_TEMPLATE.format(
            nprocs=nprocs,
            maxcore=maxcore,
            charge=charge,
            mult=mult,
            xyz_block=xyz_body(atoms),
        )
        (job_dir / f"{new_name}.inp").write_text(inp, encoding="utf-8", newline="\n")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--results-csv", default="results_b6.csv")
    parser.add_argument("--jobs-dir", default="jobs")
    parser.add_argument("--threshold", type=float, default=0.05)
    parser.add_argument("--top", type=int, default=10)
    parser.add_argument("--out-csv", default="results_b6_unique.csv")
    parser.add_argument("--out-members-csv", default="results_b6_unique_members.csv")
    parser.add_argument("--out-xyz", default="all_b6_unique.xyz")
    parser.add_argument("--refined-dir", default="jobs_refined_unique")
    parser.add_argument("--charge", type=int, default=0)
    parser.add_argument("--mult", type=int, default=1)
    parser.add_argument("--nprocs", type=int, default=8)
    parser.add_argument("--maxcore", type=int, default=2500)
    args = parser.parse_args()

    rows = read_screening(Path(args.results_csv))
    clusters = cluster_rows(rows, Path(args.jobs_dir), args.threshold)
    clusters = clusters[: args.top] if args.top > 0 else clusters

    write_unique_csv(clusters, Path(args.out_csv))
    write_member_report(clusters, Path(args.out_members_csv))
    write_unique_xyz(clusters, Path(args.out_xyz))
    prepare_refinement_inputs(
        clusters,
        Path(args.refined_dir),
        charge=args.charge,
        mult=args.mult,
        nprocs=args.nprocs,
        maxcore=args.maxcore,
    )

    print(f"Unique representatives: {len(clusters)}")
    print(f"Distance-vector RMSD threshold: {args.threshold:.3f} A")
    print(f"CSV: {args.out_csv}")
    print(f"Members CSV: {args.out_members_csv}")
    print(f"XYZ: {args.out_xyz}")
    print(f"Refinement inputs: {args.refined_dir}/")
    print()
    for idx, cluster in enumerate(clusters, start=1):
        rep = cluster["representative"]  # type: ignore[index]
        row = rep["row"]  # type: ignore[index]
        print(
            f"{idx:2d}  source #{row['rank']:>3}  {row['name']:<35} "
            f"dE={float(row['dE_kcal']):8.3f} kcal/mol  "
            f"members={len(cluster['members'])}"
        )


if __name__ == "__main__":
    main()
