#!/usr/bin/env python3
"""B6 скрининг: BP86/def2-SVP/RI — без COSX, без Freq."""
import argparse, os, glob

INPUT_TEMPLATE = """! {method} {basis} {aux} RI Opt TightSCF DefGrid2 D3BJ
! SlowConv

%pal nprocs {nprocs} end
%maxcore {maxcore}

%scf
  MaxIter 300
end

%geom
  MaxIter 300
end

* xyz {charge} {mult}
{xyz_block}*
"""

def read_xyz_body(path):
    with open(path) as f: lines = f.readlines()
    n = int(lines[0].strip())
    return "".join(lines[2:2+n])

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--configs-dir", default="configs")
    p.add_argument("--jobs-dir", default="jobs")
    p.add_argument("--method", default="BP86")
    p.add_argument("--basis", default="def2-SVP")
    p.add_argument("--aux", default="def2/J")
    p.add_argument("--charge", type=int, default=0)
    p.add_argument("--mult", type=int, default=1)
    p.add_argument("--nprocs", type=int, default=8)
    p.add_argument("--maxcore", type=int, default=2500)
    p.add_argument("--suffix", default="")
    args = p.parse_args()
    xyz_files = sorted(glob.glob(os.path.join(args.configs_dir, "*.xyz")))
    if not xyz_files:
        raise SystemExit(f"Нет XYZ в {args.configs_dir}")
    jobs_dir = args.jobs_dir + args.suffix
    os.makedirs(jobs_dir, exist_ok=True)
    for xyz in xyz_files:
        base = os.path.splitext(os.path.basename(xyz))[0]
        job_dir = os.path.join(jobs_dir, base); os.makedirs(job_dir, exist_ok=True)
        body = read_xyz_body(xyz)
        content = INPUT_TEMPLATE.format(
            method=args.method, basis=args.basis, aux=args.aux,
            nprocs=args.nprocs, maxcore=args.maxcore,
            charge=args.charge, mult=args.mult, xyz_block=body)
        with open(os.path.join(job_dir, base + ".inp"), "w") as f:
            f.write(content)
    print(f"Создано: {len(xyz_files)} inputs")
    print(f"Метод: {args.method}/{args.basis} RI (без COSX, без Freq)")
    print(f"Каталог: {jobs_dir}/")

if __name__ == "__main__":
    main()
