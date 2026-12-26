"""
validate_notebook.py
--------------------
Runs python_analysis/ITSM_Data_Analysis.ipynb from top to bottom in a FRESH kernel and checks the result.

Checks
  1. every cell runs without an error
  2. nothing is printed to stderr and no output contains the word "warning"
  3. every chart renders (a PNG image is produced; EXPECTED_CHARTS of them)
  4. no absolute path of your computer is printed in an output
  5. the notebook's final self-check ("ALL ... FINAL CHECKS PASSED") is present
  6. the KPI numbers printed by the notebook equal the KPIs recomputed from the raw CSV files,
     the cleaned CSV and the dashboard data (and MySQL, if DB_PASSWORD is set)
  7. the CSV files in database/ are byte-for-byte unchanged by the run

Run from the project root:
    python scripts/validate_notebook.py              # check only, the notebook file is not touched
    python scripts/validate_notebook.py --write      # also save the freshly executed notebook (with outputs)
    python scripts/validate_notebook.py --cwd python_analysis   # run as if Jupyter was started in that folder

Needs: pip install -r requirements.txt   (the `notebook` package brings nbclient and nbformat)
"""
import argparse
import hashlib
import json
import os
import re
import sys
from pathlib import Path

import nbformat
from nbclient import NotebookClient

ROOT = Path(__file__).resolve().parents[1]
NOTEBOOK = ROOT / "python_analysis" / "ITSM_Data_Analysis.ipynb"
EXPECTED_CHARTS = 12
sys.path.insert(0, str(ROOT / "scripts"))
import validate_kpis as vk  # noqa: E402  (reuses the independent KPI recomputation)


def fingerprints():
    return {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted((ROOT / "database").glob("*.csv"))}


def output_text(output):
    if output.output_type == "stream":
        return output.text
    if output.output_type in ("display_data", "execute_result"):
        return output.get("data", {}).get("text/plain", "")
    if output.output_type == "error":
        return "\n".join(output.get("traceback", []))
    return ""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--write", action="store_true", help="save the executed notebook (with outputs)")
    parser.add_argument("--cwd", default=".", help="folder the kernel starts in, relative to the project root")
    args = parser.parse_args()
    cwd = (ROOT / args.cwd).resolve()

    results = []

    def record(name, passed, detail=""):
        results.append((name, passed, detail))

    before = fingerprints()
    notebook = nbformat.read(NOTEBOOK, as_version=4)
    for cell in notebook.cells:           # throw away the saved outputs, so only THIS run's outputs are judged
        if cell.cell_type == "code":
            cell.outputs, cell.execution_count = [], None
    client = NotebookClient(notebook, timeout=600, kernel_name="python3", resources={"metadata": {"path": str(cwd)}})
    try:
        client.execute()
        record("1. all cells run without error", True, f"{sum(c.cell_type == 'code' for c in notebook.cells)} code cells, kernel started in {args.cwd}")
    except Exception as problem:  # noqa: BLE001
        record("1. all cells run without error", False, str(problem)[-400:])

    code_cells = [c for c in notebook.cells if c.cell_type == "code"]
    outputs = [(c, o) for c in code_cells for o in c.get("outputs", [])]
    stderr = [output_text(o)[:120] for _, o in outputs if o.output_type == "stream" and o.name == "stderr"]
    warnings = [output_text(o)[:120] for _, o in outputs if re.search("warning", output_text(o), re.I)]
    record("2. no stderr output and no warnings", not stderr and not warnings, f"stderr={len(stderr)} warnings={len(warnings)}")

    charts = sum(1 for _, o in outputs if o.output_type in ("display_data", "execute_result") and "image/png" in o.get("data", {}))
    record(f"3. all charts render ({EXPECTED_CHARTS} expected)", charts == EXPECTED_CHARTS, f"{charts} images")

    leaked = [t for t in (output_text(o) for _, o in outputs) if re.search(r"/home/|/Users/|[A-Z]:\\\\", t) or str(ROOT) in t]
    record("4. no absolute computer paths in outputs", not leaked, f"{len(leaked)} outputs")

    all_text = "\n".join(output_text(o) for _, o in outputs)
    record("5. notebook final self-check reported success", bool(re.search(r"ALL \d+ FINAL CHECKS PASSED", all_text)))

    match = re.search(r"KPI_JSON:(\{.*\})", all_text)
    if match:
        nb_kpis = json.loads(match.group(1))
        sources = {"raw CSV tables": vk.reference(), "cleaned CSV": vk.from_cleaned(), "dashboard data": vk.from_dashboard()}
        if os.getenv("DB_PASSWORD"):
            sources["MySQL"] = vk.from_mysql()
        for name, kpi in sources.items():
            diffs = [k for k in kpi if k in nb_kpis and abs(kpi[k] - nb_kpis[k]) >= 0.005]
            missing = [k for k in kpi if k not in nb_kpis and not k.startswith("flag_")]
            record(f"6. notebook KPIs equal {name}", not diffs and not missing,
                   f"{len([k for k in kpi if k in nb_kpis])} KPIs compared" + (f"; DIFFERENT: {diffs} MISSING: {missing}" if diffs or missing else ""))
    else:
        record("6. notebook KPIs equal the other sources", False, "KPI_JSON line not found in the notebook output")

    after = fingerprints()
    record("7. CSV files in database/ unchanged", before == after, f"{len(after)} files compared")

    if args.write:
        nbformat.write(notebook, NOTEBOOK)
        print(f"Executed notebook saved: {NOTEBOOK.relative_to(ROOT)}")

    width = max(len(name) for name, _, _ in results)
    print()
    for name, passed, detail in results:
        print(f"{'PASS' if passed else 'FAIL'}  {name:<{width}}  {detail}")
    failed = [r for r in results if not r[1]]
    print(f"\nRESULT: {len(results) - len(failed)} of {len(results)} checks passed")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
