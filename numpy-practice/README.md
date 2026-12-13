# NumPy Practice

Local Python 3.9+ environment in `.venv` for solving the NumPy module exercises.

## Contents

- `numpy_exercises.ipynb` — main Jupyter notebook with all exercises and saved outputs
- `solution_part_1.py` — Part 1: NumPy array exercises (1–6)
- `solution_part_2.py` — Part 2: pure Python vs vectorized NumPy tasks (1–5) + `scipy.spatial.distance.cdist` benchmark
- `solution_part_3.py` — Part 3: CrunchieMunchies calorie analysis (Task 6)
- `data/cereal.csv` — calorie dataset for Task 6

## Setup

To create or recreate the environment from `numpy-practice`:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install --upgrade pip
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m ipykernel install --sys-prefix --name numpy-practice --display-name "Python (numpy-practice)"
```

## Activate

```bash
cd numpy-practice
source .venv/bin/activate
```

Once activated, `python` and `jupyter` run from `.venv`.

## Run

- Run scripts:

```bash
python solution_part_1.py
python solution_part_2.py
python solution_part_3.py
```

- Start JupyterLab:

```bash
jupyter lab
```

When opening `numpy_exercises.ipynb` in your IDE, select the **`Python (numpy-practice)`** kernel (or the interpreter in `numpy-practice/.venv`).
