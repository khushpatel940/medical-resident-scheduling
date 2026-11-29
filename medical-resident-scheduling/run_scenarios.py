# run_scenarios.py
# Bardaan - ISE 3230 Group 6
# Runs Khush's GurobiPy model (same constraints 1-6 as ISE_3230_Project.ipynb)
# on the baseline and on every blocked-assignment scenario, then compares
# feasibility and the objective (number of consecutive high-workload pairs).
# Run generate_scenarios.py first.

import os
import pandas as pd
import matplotlib.pyplot as plt
import gurobipy as gp
from gurobipy import GRB

os.makedirs("results", exist_ok=True)

# ---- Load baseline parameters from CSV ----
params = pd.read_csv("data/baseline_parameters.csv")
I = range(1, 13)
T = range(1, 13)
D = list(params["rotation"])
H = dict(zip(params["rotation"], params["high_workload"]))
R = dict(zip(params["rotation"], params["required_months"]))
Cmin = dict(zip(params["rotation"], params["min_staffing"]))
Cmax = dict(zip(params["rotation"], params["max_staffing"]))


def load_blocks(name):
    df = pd.read_csv(f"data/scenarios/{name}.csv")
    return set(zip(df["resident"], df["month"], df["rotation"]))


def solve_model(B):
    """Khush's model with blocked set B. Returns (objective, schedule) or (None, None)."""
    model = gp.Model()
    model.Params.OutputFlag = 0

    x = model.addVars(I, T, D, vtype=GRB.BINARY)
    y = model.addVars(I, range(1, 12), vtype=GRB.BINARY)
    model.setObjective(gp.quicksum(y[i, t] for i in I for t in range(1, 12)), GRB.MINIMIZE)

    for i in I:
        for t in T:   # 1. one rotation per month
            model.addConstr(gp.quicksum(x[i, t, d] for d in D) == 1)
        for d in D:   # 2. required months
            model.addConstr(gp.quicksum(x[i, t, d] for t in T) == R[d])
    for t in T:       # 3. staffing bounds
        for d in D:
            model.addConstr(gp.quicksum(x[i, t, d] for i in I) >= Cmin[d])
            model.addConstr(gp.quicksum(x[i, t, d] for i in I) <= Cmax[d])
    for i in I:       # 4. consecutive high-workload months
        for t in range(1, 12):
            model.addConstr(y[i, t] >= gp.quicksum(H[d] * x[i, t, d] for d in D)
                            + gp.quicksum(H[d] * x[i, t + 1, d] for d in D) - 1)
    for (i, t, d) in B:   # 5. blocked assignments
        model.addConstr(x[i, t, d] == 0)
    for i in I:       # 6. no three high-workload months in a row
        for t in range(1, 11):
            model.addConstr(gp.quicksum(H[d] * x[i, k, d]
                                        for k in range(t, t + 3) for d in D) <= 2)

    model.optimize()
    if model.Status == GRB.INFEASIBLE:
        return None, None
    if model.Status != GRB.OPTIMAL:
        raise RuntimeError(f"Unexpected solver status: {model.Status}")
    schedule = {(i, t): d for i in I for t in T for d in D if x[i, t, d].X > 0.5}
    return model.ObjVal, schedule


# ---- Run every scenario ----
scenarios = ["baseline"] + [f"{lvl}_seed{s}" for lvl in ["light", "medium", "heavy"]
                            for s in [1, 2, 3, 4, 5]]
rows = []
for name in scenarios:
    B = load_blocks(name)
    obj, schedule = solve_model(B)
    level = name.split("_")[0]
    rows.append({"scenario": name, "level": level, "blocked": len(B),
                 "feasible": obj is not None, "objective": obj})
    if schedule is not None:   # save each optimized schedule
        table = pd.DataFrame([[schedule[i, t] for t in T] for i in I],
                             index=[f"Resident {i}" for i in I],
                             columns=[f"Month {t}" for t in T])
        table.to_csv(f"results/schedule_{name}.csv")
    print(name, "->", "infeasible" if obj is None else obj)

results = pd.DataFrame(rows)
results.to_csv("results/scenario_results.csv", index=False)

# ---- Summary table by level ----
summary = results.groupby("level", sort=False).agg(
    blocked_assignments=("blocked", "first"),
    scenarios=("scenario", "count"),
    feasible=("feasible", "sum"),
    avg_objective=("objective", "mean"),
    min_objective=("objective", "min"),
    max_objective=("objective", "max"),
).round(2)
summary.to_csv("results/scenario_summary.csv")
print(summary)

# ---- Figure: objective for each scenario ----
colors = {"baseline": "gray", "light": "tab:blue", "medium": "tab:orange", "heavy": "tab:red"}
fig, ax = plt.subplots(figsize=(10, 4))
for k, r in results.iterrows():
    if r["feasible"]:
        ax.bar(k, r["objective"], color=colors[r["level"]])
        ax.text(k, r["objective"] + 0.2, f"{r['objective']:.0f}", ha="center", fontsize=8)
    else:
        ax.text(k, 1, "infeasible", ha="center", va="bottom", rotation=90, fontsize=8)
ax.set_xticks(range(len(results)))
ax.set_xticklabels(results["scenario"], rotation=60, ha="right", fontsize=8)
ax.set_ylabel("Consecutive high-workload pairs")
ax.set_title("Optimal objective by scenario")
ax.set_ylim(0, results["objective"].max() + 8)
handles = [plt.Rectangle((0, 0), 1, 1, color=c) for c in colors.values()]
ax.legend(handles, [f"{k} ({v} blocks)" for k, v in
                    zip(colors, [0, 50, 150, 300])], fontsize=8, loc="upper left", ncol=4)
plt.tight_layout()
plt.savefig("results/objective_by_scenario.png", dpi=200)
print("Saved results/ and figure")
