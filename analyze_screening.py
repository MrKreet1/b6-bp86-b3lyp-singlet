#!/usr/bin/env python3
"""Анализ скрининга B6 без требования частот."""
import argparse, csv, glob, os, re

HARTREE_TO_EV   = 27.211386245988
HARTREE_TO_KCAL = 627.5094740631

def parse_energy(out_path):
    try:
        with open(out_path, errors="ignore") as f: txt = f.read()
    except OSError: return None
    m = re.findall(r"FINAL SINGLE POINT ENERGY\s+(-?\d+\.\d+)", txt)
    return float(m[-1]) if m else None

def terminated_ok(out_path):
    try:
        with open(out_path, errors="ignore") as f:
            return "ORCA TERMINATED NORMALLY" in f.read()
    except OSError: return False

def opt_converged(out_path):
    try:
        with open(out_path, errors="ignore") as f: txt = f.read()
    except OSError: return False
    return "HURRAY" in txt or "THE OPTIMIZATION HAS CONVERGED" in txt

def read_xyz(path):
    with open(path) as f: lines = f.readlines()
    n = int(lines[0].strip())
    return n, [l.rstrip("\n") for l in lines[2:2+n]]

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--jobs-dir", default="jobs")
    p.add_argument("--top", type=int, default=20)
    p.add_argument("--out-csv", default="results_b6.csv")
    p.add_argument("--out-combined", default="all_b6.xyz")
    p.add_argument("--out-best", default="best_b6.xyz")
    args = p.parse_args()

    job_dirs = sorted([d for d in glob.glob(os.path.join(args.jobs_dir, "*"))
                       if os.path.isdir(d)])
    rows = []
    for d in job_dirs:
        name = os.path.basename(d)
        out  = os.path.join(d, name + ".out")
        xyz  = os.path.join(d, name + ".xyz")
        if not os.path.isfile(out):
            rows.append(dict(name=name, status="NO_OUT", energy=None, xyz=None))
            continue
        ended  = terminated_ok(out)
        conv   = opt_converged(out)
        energy = parse_energy(out)
        has_xyz = os.path.isfile(xyz)
        if ended and conv and energy is not None and has_xyz: status = "OK"
        elif ended and energy is not None and has_xyz: status = "NOT_CONVERGED"
        elif ended: status = "NO_ENERGY"
        else: status = "CRASHED"
        rows.append(dict(name=name, status=status, energy=energy,
                         xyz=xyz if has_xyz else None))

    valid = [r for r in rows if r["status"] == "OK"]
    valid.sort(key=lambda r: r["energy"])
    others = [r for r in rows if r["status"] != "OK"]

    if valid:
        e_min = valid[0]["energy"]
        for r in valid:
            r["dE_eV"]   = (r["energy"] - e_min) * HARTREE_TO_EV
            r["dE_kcal"] = (r["energy"] - e_min) * HARTREE_TO_KCAL

    with open(args.out_csv, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["rank","name","status","E_hartree","dE_eV","dE_kcal"])
        for i, r in enumerate(valid, start=1):
            w.writerow([i, r["name"], r["status"], f"{r['energy']:.8f}",
                        f"{r['dE_eV']:.4f}", f"{r['dE_kcal']:.3f}"])
        for r in others:
            w.writerow(["-", r["name"], r["status"],
                        f"{r['energy']:.8f}" if r["energy"] is not None else "", "", ""])

    with open(args.out_combined, "w") as fout:
        for i, r in enumerate(valid, start=1):
            n, atoms = read_xyz(r["xyz"])
            fout.write(f"{n}\nrank={i} E={r['energy']:.8f} Eh dE={r['dE_kcal']:.3f} kcal/mol  {r['name']}\n")
            for a in atoms: fout.write(a + ("\n" if not a.endswith("\n") else ""))

    if valid:
        n, atoms = read_xyz(valid[0]["xyz"])
        with open(args.out_best, "w") as f:
            f.write(f"{n}\nB6 minimum: {valid[0]['name']} E={valid[0]['energy']:.8f}\n")
            for a in atoms: f.write(a + ("\n" if not a.endswith("\n") else ""))

    from collections import Counter
    print("\n=== СТАТИСТИКА ===")
    for k, v in Counter(r["status"] for r in rows).most_common():
        print(f"  {k:15s} {v}")
    print(f"\n=== ТОП-{args.top} ПО ЭНЕРГИИ ===")
    print(f"{'#':>3}  {'name':35s}  {'E (Ha)':>14s}  {'dE eV':>8s}  {'dE kcal':>10s}")
    for i, r in enumerate(valid[:args.top], start=1):
        print(f"{i:>3}  {r['name']:35s}  {r['energy']:>14.8f}  "
              f"{r['dE_eV']:>8.4f}  {r['dE_kcal']:>10.3f}")
    if valid:
        print(f"\nЛучший: {valid[0]['name']}  E={valid[0]['energy']:.8f}")
    print(f"\nCSV: {args.out_csv}")
    print(f"XYZ: {args.out_combined}")
    print(f"Best: {args.out_best}")

if __name__ == "__main__":
    main()
