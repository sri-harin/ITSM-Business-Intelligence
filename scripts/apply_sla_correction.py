"""
apply_sla_correction.py
-----------------------
Applies the project's single SLA rule to the dataset:

    A ticket's sla_id must be the SLA row whose `priority` equals the ticket's `priority`
    (Critical -> 1 -> 4 h, High -> 2 -> 8 h, Medium -> 3 -> 24 h, Low -> 4 -> 48 h).

What it does
  1. database/tickets.csv         -> rewrites ONLY the sla_id column (all other text is untouched).
  2. database/cleaned_itsm_data.csv -> rebuilds the merged dataset with the same logic as the
                                        Jupyter notebook (6 tables merged, resolution_hours,
                                        sla_target_hours, sla_breached).

It is safe to run more than once (idempotent). Run from the project root:

    python scripts/apply_sla_correction.py
"""
import csv
import re
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "database"


def load_tables():
    na = ["NULL"]
    return {
        "tickets": pd.read_csv(DB / "tickets.csv", na_values=na),
        "employees": pd.read_csv(DB / "employees.csv"),
        "departments": pd.read_csv(DB / "departments.csv"),
        "technicians": pd.read_csv(DB / "technicians.csv"),
        "categories": pd.read_csv(DB / "categories.csv"),
        "sla": pd.read_csv(DB / "sla.csv"),
    }


def fix_tickets_csv(sla):
    """Rewrite only the 5th column (sla_id) of tickets.csv, keeping every other byte as it was."""
    priority_to_sla = dict(zip(sla["priority"], sla["sla_id"]))
    path = DB / "tickets.csv"
    with open(path, newline="") as f:
        lines = f.read().split("\n")
    header, body = lines[0], lines[1:]
    cols = next(csv.reader([header]))
    p_idx, s_idx = cols.index("priority"), cols.index("sla_id")
    changed, out = 0, [header]
    for line in body:
        if not line.strip():
            out.append(line)
            continue
        fields = next(csv.reader([line]))
        wanted = str(priority_to_sla[fields[p_idx]])
        if fields[s_idx] != wanted:
            # sla_id is the 5th, never-quoted numeric field: replace it in place
            line, n = re.subn(r"^((?:[^,]*,){4})\d+,", lambda m: m.group(1) + wanted + ",", line, count=1)
            assert n == 1, f"could not patch line: {line[:60]}"
            changed += 1
        out.append(line)
    with open(path, "w", newline="") as f:
        f.write("\n".join(out))
    return changed


def build_cleaned():
    t = load_tables()
    tk = t["tickets"].copy()
    tk["created_at"] = pd.to_datetime(tk["created_at"])
    tk["resolved_at"] = pd.to_datetime(tk["resolved_at"])
    tk["resolution_hours"] = (tk["resolved_at"] - tk["created_at"]).dt.total_seconds() / 3600
    tk["month"] = tk["created_at"].dt.strftime("%Y-%m")
    df = tk.merge(t["employees"][["employee_id", "department_id"]], on="employee_id", how="left")
    df = df.merge(t["departments"], on="department_id", how="left")
    df = df.merge(t["categories"], on="category_id", how="left")
    df = df.merge(t["technicians"][["technician_id", "technician_name"]], on="technician_id", how="left")
    sla = t["sla"].rename(columns={"resolution_hours": "sla_target_hours"})
    df = df.merge(sla[["sla_id", "sla_target_hours"]], on="sla_id", how="left")
    df["sla_breached"] = (df["resolution_hours"] > df["sla_target_hours"]).astype(int)
    # keep the same column order as the original cleaned file
    order = list(pd.read_csv(DB / "cleaned_itsm_data.csv", nrows=0).columns)
    df = df[order]
    df.to_csv(DB / "cleaned_itsm_data.csv", index=False, lineterminator="\r\n")
    return df


if __name__ == "__main__":
    sla = pd.read_csv(DB / "sla.csv")
    n = fix_tickets_csv(sla)
    print(f"tickets.csv: {n} rows had a sla_id that did not match their priority and were corrected.")
    df = build_cleaned()
    done = df["status"].isin(["Resolved", "Closed"]).sum()
    print(f"cleaned_itsm_data.csv rebuilt: {len(df)} rows, {df.shape[1]} columns.")
    print(f"SLA breaches: {int(df['sla_breached'].sum())} of {int(done)} completed tickets "
          f"({100 - df['sla_breached'].sum() / done * 100:.2f}% compliance).")
