# SLA Rules and the Data Correction

## 1. The rule used everywhere

| Item | Definition |
| :--- | :--- |
| Target hours | `sla.resolution_hours` of the ticket's **priority**: Critical 4, High 8, Medium 24, Low 48 |
| Resolution hours | `resolved_at - created_at` (only `Resolved` / `Closed` tickets have a value) |
| SLA breached | Resolution hours **greater than** the target |
| SLA compliance % | `100 - breaches / completed tickets x 100` |

Open, pending and in-progress tickets are **not** judged, because they have no resolution time yet. The same rule is used in MySQL (`sql/04_kpi_validation.sql`), Python (`scripts/apply_sla_correction.py`, the notebook logic), the Flask app (priority -> `sla_id` map) and the dashboard.

## 2. What was wrong

In the original dataset **all 500 tickets** carried an `sla_id` that belonged to a different priority. Example: ticket 1 is *High* but had `sla_id = 1` (the *Critical*, 4-hour SLA). The Flask app, however, maps priority to SLA correctly, so tickets created through the app followed a different rule from the seeded data.

**Fix:** `sla_id` was recalculated from `priority` for every ticket (`scripts/apply_sla_correction.py`). Nothing else in `tickets.csv` changed (all other columns are byte-identical). `cleaned_itsm_data.csv` was rebuilt with the same logic as the notebook; only `sla_id`, `sla_target_hours` and `sla_breached` changed.

## 3. Old vs corrected results

Completed tickets: **200** (50 per priority).

| Measure | Old (wrong mapping) | Corrected (priority-matched) |
| :--- | :---: | :---: |
| SLA breaches | 155 | **155** |
| SLA compliance (completed tickets) | 22.50 % | **22.50 %** |

> **The totals are equal by coincidence.** The breakdowns below show the old numbers were not correct.

**By priority**

| Priority | Target (h) | Avg resolution (h) | Breaches - old | Breaches - corrected | Compliance - old | Compliance - corrected |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| Critical | 4 | 46.84 | 25 | **48** | 50.00 % | **4.00 %** |
| High | 8 | 51.12 | 48 | **46** | 4.00 % | **8.00 %** |
| Medium | 24 | 47.72 | 45 | **37** | 10.00 % | **26.00 %** |
| Low | 48 | 47.28 | 37 | **24** | 26.00 % | **52.00 %** |

**By technician (SLA breaches)**

| Technician | Completed | Old | Corrected |
| :--- | :---: | :---: | :---: |
| Divya Raj | 25 | 12 | **25** (highest) |
| Anitha P | 25 | 13 | 23 |
| Arun Kumar | 25 | 25 (was highest) | 23 |
| Karthik S | 25 | 23 | 23 |
| Priya Sharma | 25 | 23 | 19 |
| Meena R | 25 | 22 | 18 |
| Rahul Verma | 26 | 19 | 12 |
| Vijay Kumar | 24 | 18 | 12 |

**Do not read the technician table as a performance ranking.** In this dataset every technician handles tickets of **one single priority** (two technicians per priority), so a technician's breach count mostly reflects the SLA target of that priority. If each priority's overall breach rate (Critical 96 %, High 92 %, Medium 74 %, Low 48 %) is applied to each technician's completed tickets, the result is within one ticket of the real count for all eight technicians:

| Technician | Priority handled (target) | Completed | Breaches | Expected from priority alone |
| :--- | :--- | :---: | :---: | :---: |
| Anitha P | Critical (4 h) | 25 | 23 | 24.0 |
| Divya Raj | Critical (4 h) | 25 | 25 | 24.0 |
| Arun Kumar | High (8 h) | 25 | 23 | 23.0 |
| Karthik S | High (8 h) | 25 | 23 | 23.0 |
| Meena R | Medium (24 h) | 25 | 18 | 18.5 |
| Priya Sharma | Medium (24 h) | 25 | 19 | 18.5 |
| Rahul Verma | Low (48 h) | 26 | 12 | 12.5 |
| Vijay Kumar | Low (48 h) | 24 | 12 | 11.5 |

So "Divya Raj has the most breaches" is true, but it says nothing about her work quality: she only handles Critical tickets with a 4-hour target. The same limitation applies to every technician chart in the notebook and the dashboard (breaches, resolution time, CSAT). With this data it is not possible to say which technician performs better.

**What the previous live dashboard showed.** Before this correction the dashboard did not read the dataset: it generated tickets with a random-number generator tuned to the headline KPIs. It displayed 137 breaches and 72.60 % compliance (calculated over all 500 tickets), technician names that are not in the data, and different SLA targets. It now embeds the real 500 rows.

## 4. How to read the result

* Average resolution time is almost the same for every priority (about 47-51 hours), so Critical tickets are not resolved faster than Low ones. That is why Critical (4 h) and High (8 h) compliance is very low. Each priority is served by two dedicated technicians and raised by two dedicated departments, so the data cannot separate the effect of the priority from the effect of the people handling it.
* This pattern is a property of the **synthetic** dataset (resolution hours are spread roughly evenly between 1 and 96). It should be described as a finding about this dataset, not about real IT operations.

## 5. Reproduce / verify

```bash
python scripts/apply_sla_correction.py      # re-applies the rule (safe to repeat)
python scripts/build_dashboard_data.py      # re-embeds the data in the dashboard
python scripts/validate_kpis.py             # compares raw CSVs, cleaned CSV, dashboard (and MySQL if DB_PASSWORD is set)
```
