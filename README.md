# Medical Resident Rotation Scheduling

ISE 3230 | Group 6 | The Ohio State University

## Overview

This project uses mixed-integer linear programming to schedule 12 medical residents across six rotations over 12 months. The objective is to minimize consecutive high-workload rotation pairs while meeting rotation requirements and monthly staffing bounds. ICU, ED and Wards are classified as high-workload rotations. No resident may have three consecutive high-workload months.

## Files

- `ISE_3230_Project.ipynb`: baseline formulation, solution, validation and schedule visualization.
- `generate_scenarios.py`: generates baseline parameters and blocked-assignment scenarios using fixed random seeds.
- `run_scenarios.py`: solves the baseline and all 15 restricted scenarios.
- `data/`: synthetic baseline parameters and scenario restrictions.
- `results/`: saved schedules, scenario results, summary table and objective chart.

## Running the model

Python and a valid Gurobi license are required. From the repository root:

```bash
python -m pip install -r requirements.txt
python generate_scenarios.py
python run_scenarios.py
```

Open `ISE_3230_Project.ipynb` in Jupyter or VS Code and run all cells to reproduce the baseline analysis. Running the scripts overwrites the scenario data and result files. Optimal schedules may differ between solver runs.

## Results

The saved baseline solution has an objective of 22. The scenario analysis uses five seeds at each restriction level, with each block excluding one resident-month-rotation assignment.

| Scenario | Blocks per scenario | Feasible runs | Mean objective (feasible runs) |
| --- | ---: | ---: | ---: |
| Baseline | 0 | 1/1 | 22.00 |
| Light | 50 | 5/5 | 22.00 |
| Medium | 150 | 5/5 | 22.00 |
| Heavy | 300 | 3/5 | 23.33 |

Two heavy scenarios were reported infeasible. The results are based on synthetic data, not actual hospital schedules.

![Optimal objective by scenario](results/objective_by_scenario.png)
