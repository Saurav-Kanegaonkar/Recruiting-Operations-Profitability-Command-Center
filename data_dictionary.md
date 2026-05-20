# Data Dictionary

| Table | Grain | Purpose |
|---|---|---|
| `offices.csv` | Office | Region, timezone, currency, consultant count, and market maturity. |
| `consultants.csv` | Consultant | Office assignment, seniority, quarterly quota, and client book size. |
| `monthly_operations.csv` | Month x office x business unit | Funnel, revenue, cost, acquisition spend, forecast, CRM, and workflow metrics. |
| `data_quality_audit.csv` | Office x data check | CRM integrity checks for missing owners, stale dates, FX normalization, duplicates, feedback, and source mapping. |
| `workflow_audit.csv` | Office x workflow step | Automation coverage, manual hours, cycle time, and rework rate. |
| `recommended_actions.csv` | Action | Process, finance, BI, and governance recommendations with expected impact. |
| `analysis/outputs/summary.json` | Portfolio summary | Static application payload. |
| `analysis/outputs/priority_queue.csv` | Office | Ranked office action queue. |
| `analysis/outputs/forecast_by_business_unit.csv` | Business unit | Forecast range, ROI, and action guidance. |
| `analysis/outputs/governance_queue.csv` | Data check | Ranked governance exceptions. |
