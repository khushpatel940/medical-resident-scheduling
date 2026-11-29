# generate_scenarios.py
# Bardaan - ISE 3230 Group 6
# 1) Saves the baseline parameters (from Khush's notebook) to a CSV file.
# 2) Creates light / medium / heavy blocked-assignment scenarios.
#    A blocked assignment (resident, month, rotation) means that resident
#    cannot be assigned to that rotation in that month.
#    Blocks are picked at random, but with a fixed seed so anyone can recreate them.

import os
import random
import pandas as pd

os.makedirs("data/scenarios", exist_ok=True)

# ---- Baseline parameters (kept unchanged) ----
baseline = pd.DataFrame({
    "rotation":        ["ICU", "ED", "Wards", "IM", "Clinic", "Elective"],
    "required_months": [2, 2, 3, 2, 1, 2],
    "min_staffing":    [2, 2, 3, 2, 1, 2],
    "max_staffing":    [3, 3, 4, 3, 2, 2],
    "high_workload":   [1, 1, 1, 0, 0, 0],
})
baseline.to_csv("data/baseline_parameters.csv", index=False)

residents = range(1, 13)
months = range(1, 13)
rotations = list(baseline["rotation"])

# all 12 x 12 x 6 = 864 possible (resident, month, rotation) assignments
all_cells = [(i, t, d) for i in residents for t in months for d in rotations]

# ---- Scenario settings ----
levels = {"light": 50, "medium": 150, "heavy": 300}   # number of blocked assignments
seeds = [1, 2, 3, 4, 5]                                # 5 random scenarios per level

# baseline scenario = no blocks
pd.DataFrame(columns=["resident", "month", "rotation"]).to_csv(
    "data/scenarios/baseline.csv", index=False)

for level, n_blocks in levels.items():
    for seed in seeds:
        random.seed(seed)
        blocks = random.sample(all_cells, n_blocks)
        df = pd.DataFrame(blocks, columns=["resident", "month", "rotation"])
        df = df.sort_values(["resident", "month"])
        df.to_csv(f"data/scenarios/{level}_seed{seed}.csv", index=False)

print("Saved data/baseline_parameters.csv and",
      len(levels) * len(seeds), "scenario files in data/scenarios/")
