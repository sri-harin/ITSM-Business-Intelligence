# Python Notebook (Step 3) — Execution and Validation Report

Everything below was actually executed. Items that were **not** tested are listed in section 5.

## 1. Environment used

| Item | Primary run | Compatibility run |
| :--- | :--- | :--- |
| OS / Python | Linux, Python 3.12.3 | same |
| Installed from | a **fresh virtual environment built only from `requirements.txt`** | `pandas<3` (pandas 2.x) in a second fresh environment |
| pandas / NumPy | 3.1.2 / 2.5.5 | 2.3.3 / 2.3.5 |
| Matplotlib / Seaborn | 3.11.2 / 0.13.2 | 3.11.2 / 0.13.2 |
| Jupyter pieces | notebook 7.7.0, nbclient 0.11.0, ipykernel 7.4.0 | same |
| Database for the SQL cross-check | MariaDB 10.11.14 (MySQL-compatible), database `itsm_db` built from `sql/01` + `sql/02` | — |

> **Reported by the project owner, not verified here:** the notebook was also executed locally on Python 3.14.2. That run was not observed, so it is not counted in the results below.

"Restart the kernel and run all" was done with `scripts/validate_notebook.py`, which starts a **brand-new kernel**, throws away every saved output, and runs all 37 code cells in order.

## 2. Tests executed and results

Each run applies the same checks (`scripts/validate_notebook.py`):
(1) all cells run without error, (2) no stderr output and no "warning" text, (3) 12 charts rendered as images, (4) no absolute computer path printed, (5) the notebook's own final self-check passed, (6) the KPIs printed by the notebook equal KPIs recomputed independently, (7) the CSV files in `database/` are unchanged (SHA-256 before and after).

| Run | Result |
| :--- | :--- |
| A. Kernel started in the project root, pandas 3.1.2 | **9 of 9 passed** |
| B. Kernel started inside `python_analysis/` (how Jupyter opens the file) | **9 of 9 passed** |
| C. pandas 2.3.3 environment | **9 of 9 passed** |
| D. Same as A with `DB_PASSWORD` set (adds the MySQL comparison) | **10 of 10 passed** |

**Failed tests in the positive runs: 0.**

What check (6) compared — 21 KPIs per source — all equal:

| Notebook value | Expected / source |
| :--- | :--- |
| Total 500, Completed 200, Pending 300, Completion 40.00 %, Avg CSAT 4.00, Critical 125 | headline values requested |
| SLA breaches 155, SLA compliance 22.50 % (completed tickets only) | headline values requested |
| Breaches per priority: Critical 48, High 46, Medium 37, Low 24 | recomputed from the raw CSVs |
| Breaches per technician (8 values, e.g. Divya Raj 25, Rahul Verma 12) | recomputed from the raw CSVs |
| all of the above | also equal to `cleaned_itsm_data.csv`, the data embedded in the dashboard, and MySQL (query results from `tickets`, `sla`, `technicians`) |

No value differed from the expected values, so nothing had to be investigated or explained.

Checks that run **inside** the notebook every time (and stop it if they fail): 29 data-quality checks (29 passed), merge checks (`validate="m:1"`, 500 rows before and after, no missing names or SLA targets), "merged table equals `cleaned_itsm_data.csv`", "every priority uses its own SLA target (4/8/24/48 h)", "ratings = completed tickets", and 7 final checks (7 passed).

## 3. Negative tests (does the validator really catch problems?)

| Test | Expected | Observed |
| :--- | :--- | :--- |
| Copy of the project with the **old, uncorrected** `database/` files | fail | Notebook stopped at the SLA-target assertion ("wrong SLA target for Critical"); validator reported failures (3 of 7 checks passed) |
| Copy with **one ticket** given the wrong `sla_id` | fail | Stopped at "wrong SLA target for High"; validator reported failures (3 of 7 passed) |

These tests also exposed a weakness in my first version of the validator (old saved outputs of later cells could make checks pass by accident). It was fixed (outputs are now cleared before every run) and the two tests above were repeated after the fix.

## 4. Visual review of the 12 charts

I looked at every chart (reduced-size contact sheets). Problems found and fixed before the final run: legends covering bars or labels (priority status mix, technician workload, department completion, SLA by priority, CSAT by technician); donut percentages hard to read on dark colours; SLA-target labels overlapping boxes. Two wording problems in the Markdown notes were also corrected: the notebook now says that customers whose SLA was missed rated very slightly **higher**, not "the same", and it points out that every department raises tickets in only two categories. After the fixes I reviewed the charts again.

## 5. Limitations — NOT tested

* **MySQL 8.0** itself (the cross-check used MariaDB 10.11).
* **Windows and macOS**, and any Python other than 3.12 (the Python 3.14.2 run reported by the project owner was not verified).
* The browser version of Jupyter (clicking *Restart & Run All*). The fresh-kernel run uses the same engine (`ipykernel`) but not the web page.
* The technician commentary in notebook Sections 15, 17 and 19 was written before it was established that each technician handles a single priority. The notebook was deliberately left unchanged; read those passages together with the caveat in [`sla_rules_and_correction.md`](sla_rules_and_correction.md).
* Library versions other than the two combinations above. `requirements.txt` does not pin pandas/Matplotlib/Seaborn.
* Chart review was by eye on reduced-size images, not pixel-level or on a phone.
* Static sentences in the Markdown notes (for example "60–65 tickets per department") were checked against the data when written but do not update themselves; the **Key insights** list in Section 19 *is* computed from the data. If the dataset changes, re-read the notes.
* The notebook file is about 1 MB because the 12 charts are saved inside it, so GitHub can show them without running anything.
* Unresolved tickets are not judged for SLA because the data has no "as of" date; overdue open tickets are therefore not counted as breaches.

## 6. Reproduce

```bash
pip install -r requirements.txt
python scripts/validate_notebook.py                 # check only, notebook file untouched
python scripts/validate_notebook.py --write         # also saves the freshly executed notebook
DB_PASSWORD=... python scripts/validate_notebook.py # adds the MySQL comparison
```
