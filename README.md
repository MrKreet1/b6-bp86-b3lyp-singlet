# B6 DFT Screening and Refinement

This repository contains scripts and compact results for a DFT search of low-energy neutral singlet B6 cluster structures.

The workflow has two stages:

1. Broad geometry screening of 108 starting configurations at `BP86/def2-SVP`.
2. Refinement of the five best screening candidates at `B3LYP/def2-TZVP` with harmonic frequency analysis.

Full academic discussion is available in [report_b6.md](report_b6.md).

## Key Result

The lowest refined electronic energy was obtained for:

```text
rank02_trig_bipyr_plus1_nn1.65_pert1
E = -148.744821580568 Hartree
lowest positive frequency = 344.74 cm^-1
n_imag = 0
```

All five refined top candidates are true minima at the selected level of theory.

## Repository Contents

| Path | Description |
|---|---|
| `report_b6.md` | detailed academic report in Russian |
| `generate_configs.py` | generates 108 starting B6 geometries |
| `make_inputs.py` | creates ORCA inputs for screening |
| `run_batch.sh` | runs ORCA jobs sequentially |
| `analyze_screening.py` | parses screening jobs without frequency requirement |
| `refine_top.py` | prepares top-N structures for refinement |
| `analyze_results.py` | parses refined jobs and classifies frequencies |
| `configs/` | starting XYZ geometries |
| `results_b6.csv` | screening energy table |
| `results_b6_refined.csv` | refined energy and frequency table |
| `best_b6_refined.xyz` | best refined structure by electronic energy |
| `all_b6_refined.xyz` | all refined minima in one XYZ file |
| `GITHUB_IMPORT.md` | practical GitHub import notes |

The raw ORCA working directories `jobs/` and `jobs_refined/` are ignored by default because they contain large generated files. Keep them locally or archive them via GitHub Releases, Git LFS, Zenodo, or another data repository if full raw-data preservation is required.

## Methods

Screening level:

```text
BP86 def2-SVP def2/J RI Opt TightSCF DefGrid2 D3BJ
```

Refinement level:

```text
B3LYP def2-TZVP def2/J RIJCOSX TightOpt Freq VeryTightSCF DefGrid3 D3BJ
```

All calculations in the current dataset use charge `0` and multiplicity `1`.

## Requirements

- Python 3.10 or newer
- `numpy`
- ORCA available in `PATH`
- Bash-compatible shell for `run_batch.sh`

Install the Python dependency:

```bash
pip install -r requirements.txt
```

## Reproduce the Workflow

Generate starting geometries:

```bash
python generate_configs.py
```

Create screening inputs:

```bash
python make_inputs.py
```

Run screening jobs:

```bash
./run_batch.sh jobs
```

Analyze screening:

```bash
python analyze_screening.py --jobs-dir jobs --out-csv results_b6.csv --out-combined all_b6.xyz --out-best best_b6.xyz
```

Prepare the five best structures for refinement:

```bash
python refine_top.py --jobs-dir jobs --refined-dir jobs_refined --top 5
```

Run refinement jobs:

```bash
./run_batch.sh jobs_refined
```

Analyze refined calculations:

```bash
python analyze_results.py --jobs-dir jobs_refined --out-csv results_b6_refined.csv --out-combined all_b6_refined.xyz --out-best best_b6_refined.xyz
```

## Notes

- `results_b6.csv` reports optimized screening structures, but screening jobs do not include frequency calculations.
- `results_b6_refined.csv` is the frequency-verified table. In the current dataset all refined candidates are `MIN` with `n_imag = 0`.
- The labels of refined structures reflect their starting geometry names. Near-identical refined energies indicate convergence to the same or practically equivalent minimum.

