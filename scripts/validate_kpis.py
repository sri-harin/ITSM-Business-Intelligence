"""
validate_kpis.py
----------------
Checks that every layer of the project reports the SAME numbers.

  reference : recomputed from the six raw CSV tables (database/*.csv), applying the SLA rule independently
  compared  : database/cleaned_itsm_data.csv  |  data embedded in powerbi/interactive_dashboard.html
              |  MySQL itsm_db (only if DB_PASSWORD is set in the environment)

SLA rule: target = sla.resolution_hours of the ticket's PRIORITY; breached = resolution hours > target;
          compliance % = 100 - breaches / completed tickets * 100.

Run from the project root:        python scripts/validate_kpis.py
With MySQL as well (PowerShell):  $env:DB_PASSWORD="your_password"; python scripts/validate_kpis.py
Exit code is 0 only if every comparison passes.
"""
import json
import os
import re
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "database"
DONE = ["Resolved", "Closed"]


def kpis(df):
    """df needs: ticket_id, status, priority, technician_name, satisfaction_rating, resolution_hours, target"""
    done = df[df["status"].isin(DONE)]
    br = (done["resolution_hours"] > done["target"])
    out = {
        "total_tickets": len(df), "completed": len(done), "pending": len(df) - len(done),
        "completion_pct": round(len(done) / len(df) * 100, 2),
        "avg_csat": round(done["satisfaction_rating"].mean(), 2),
        "critical": int((df["priority"] == "Critical").sum()),
        "sla_breaches": int(br.sum()), "sla_compliance_pct": round(100 - br.sum() / len(done) * 100, 2),
        "avg_resolution_hrs": round(done["resolution_hours"].mean(), 2),
    }
    for p in ["Critical", "High", "Medium", "Low"]:
        out[f"breaches[{p}]"] = int(br[done["priority"] == p].sum())
    for t, n in done.assign(b=br).groupby("technician_name")["b"].sum().items():
        out[f"breaches[{t}]"] = int(n)
    return out


def reference():
    t = pd.read_csv(DB / "tickets.csv", na_values=["NULL"], parse_dates=["created_at", "resolved_at"])
    sla = pd.read_csv(DB / "sla.csv").rename(columns={"resolution_hours": "target"})
    te = pd.read_csv(DB / "technicians.csv")[["technician_id", "technician_name"]]
    t["resolution_hours"] = (t["resolved_at"] - t["created_at"]).dt.total_seconds() / 3600
    t = t.merge(sla[["priority", "target"]], on="priority").merge(te, on="technician_id")  # SLA matched on PRIORITY
    return kpis(t)


def from_cleaned():
    d = pd.read_csv(DB / "cleaned_itsm_data.csv").rename(columns={"sla_target_hours": "target"})
    out = kpis(d)
    out["flag_sum_breaches"] = int(d["sla_breached"].sum())  # the stored flag must agree too
    return out


def from_dashboard():
    html = (ROOT / "powerbi" / "interactive_dashboard.html").read_text(encoding="utf-8")
    block = re.search(r"const DATA=(\[.*?\]);\n/\*DATA_END\*/", html, re.S).group(1)
    d = pd.DataFrame(json.loads(block)).rename(columns={
        "id": "ticket_id", "st": "status", "pri": "priority", "tech": "technician_name",
        "csat": "satisfaction_rating", "hrs": "resolution_hours", "tgt": "target"})
    out = kpis(d)
    out["flag_sum_breaches"] = int(d["br"].sum())
    return out


def from_mysql():
    import mysql.connector
    c = mysql.connector.connect(host=os.getenv("DB_HOST", "localhost"), user=os.getenv("DB_USER", "root"),
                                password=os.environ["DB_PASSWORD"], database=os.getenv("DB_NAME", "itsm_db"))
    q = """SELECT t.ticket_id, t.status, t.priority, te.technician_name, t.satisfaction_rating,
                  TIMESTAMPDIFF(SECOND, t.created_at, t.resolved_at)/3600 AS resolution_hours, s.resolution_hours AS target
           FROM tickets t JOIN sla s ON s.sla_id = t.sla_id JOIN technicians te ON te.technician_id = t.technician_id
           WHERE t.ticket_id <= 500"""   # ignore tickets created later through the Flask form
    cur = c.cursor(dictionary=True)
    cur.execute(q)
    d = pd.DataFrame(cur.fetchall())
    for col in ["satisfaction_rating", "resolution_hours", "target"]:
        d[col] = pd.to_numeric(d[col])
    c.close()
    return kpis(d)


if __name__ == "__main__":
    ref = reference()
    sources = {"cleaned CSV": from_cleaned(), "dashboard": from_dashboard()}
    if os.getenv("DB_PASSWORD"):
        sources["MySQL"] = from_mysql()
    else:
        print("(MySQL check skipped: set DB_PASSWORD to include it)\n")
    failed = 0
    print(f"{'KPI':32}{'reference':>12}" + "".join(f"{n:>14}" for n in sources))
    for k, v in ref.items():
        row, ok_all = f"{k:32}{v:>12}", True
        for n, s in sources.items():
            ok = abs(s[k] - v) < 0.005
            ok_all &= ok
            row += f"{('OK' if ok else 'DIFF ' + str(s[k])):>14}"
        failed += (not ok_all)
        print(row)
    for n, s in sources.items():
        if "flag_sum_breaches" in s:
            ok = s["flag_sum_breaches"] == ref["sla_breaches"]
            failed += (not ok)
            print(f"stored breach flags in {n}: {s['flag_sum_breaches']} -> {'OK' if ok else 'DIFF'}")
    print("\nRESULT:", "ALL CHECKS PASSED" if not failed else f"{failed} CHECK(S) FAILED")
    sys.exit(1 if failed else 0)
