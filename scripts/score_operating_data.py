import csv
import json
import math
import random
from collections import defaultdict
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
OUTPUT_DIR = ROOT / "analysis" / "outputs"
MONTHS = ["2025-10", "2025-11", "2025-12", "2026-01", "2026-02", "2026-03"]

OFFICES = [
    {
        "office_id": "OFF_US_HQ",
        "office": "US Headquarters",
        "region": "North America",
        "timezone": "America/New_York",
        "currency": "USD",
        "consultants": 13,
        "market_maturity": 1.08,
    },
    {
        "office_id": "OFF_US_WEST",
        "office": "US West",
        "region": "North America",
        "timezone": "America/Los_Angeles",
        "currency": "USD",
        "consultants": 8,
        "market_maturity": 1.01,
    },
    {
        "office_id": "OFF_SEOUL",
        "office": "Seoul",
        "region": "APAC",
        "timezone": "Asia/Seoul",
        "currency": "KRW",
        "consultants": 12,
        "market_maturity": 1.12,
    },
    {
        "office_id": "OFF_TOKYO",
        "office": "Tokyo",
        "region": "APAC",
        "timezone": "Asia/Tokyo",
        "currency": "JPY",
        "consultants": 7,
        "market_maturity": 0.96,
    },
    {
        "office_id": "OFF_SINGAPORE",
        "office": "Singapore",
        "region": "APAC",
        "timezone": "Asia/Singapore",
        "currency": "SGD",
        "consultants": 6,
        "market_maturity": 1.04,
    },
    {
        "office_id": "OFF_FRANKFURT",
        "office": "Frankfurt",
        "region": "Europe",
        "timezone": "Europe/Berlin",
        "currency": "EUR",
        "consultants": 5,
        "market_maturity": 0.91,
    },
    {
        "office_id": "OFF_TORONTO",
        "office": "Toronto",
        "region": "North America",
        "timezone": "America/Toronto",
        "currency": "CAD",
        "consultants": 5,
        "market_maturity": 0.94,
    },
]

BUSINESS_UNITS = [
    {
        "business_unit": "Executive Search",
        "service_line": "Recruiting Intelligence",
        "fee_usd": 38500,
        "gross_margin": 0.58,
        "base_reqs": 10,
        "submit_rate": 5.8,
        "interview_rate": 0.43,
        "placement_rate": 0.31,
    },
    {
        "business_unit": "Technical Recruiting",
        "service_line": "Recruiting Intelligence",
        "fee_usd": 24500,
        "gross_margin": 0.50,
        "base_reqs": 17,
        "submit_rate": 6.7,
        "interview_rate": 0.38,
        "placement_rate": 0.23,
    },
    {
        "business_unit": "HR Consulting",
        "service_line": "Consulting Intelligence",
        "fee_usd": 31200,
        "gross_margin": 0.63,
        "base_reqs": 8,
        "submit_rate": 3.1,
        "interview_rate": 0.52,
        "placement_rate": 0.28,
    },
    {
        "business_unit": "Leadership Development",
        "service_line": "Consulting Intelligence",
        "fee_usd": 18500,
        "gross_margin": 0.67,
        "base_reqs": 7,
        "submit_rate": 2.7,
        "interview_rate": 0.57,
        "placement_rate": 0.26,
    },
    {
        "business_unit": "AI Platform Enablement",
        "service_line": "AI Platform Intelligence",
        "fee_usd": 16200,
        "gross_margin": 0.72,
        "base_reqs": 6,
        "submit_rate": 2.2,
        "interview_rate": 0.61,
        "placement_rate": 0.34,
    },
]

FX_TO_USD = {
    "USD": 1.00,
    "KRW": 0.00074,
    "JPY": 0.0067,
    "SGD": 0.74,
    "EUR": 1.09,
    "CAD": 0.73,
}


def write_csv(path, rows, fieldnames):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def clamp(value, low, high):
    return max(low, min(high, value))


def local_amount(usd_amount, currency):
    return round(usd_amount / FX_TO_USD[currency], 0)


def generate_data():
    rng = random.Random(42626)
    DATA_DIR.mkdir(exist_ok=True)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    offices = []
    for office in OFFICES:
        offices.append(
            {
                "office_id": office["office_id"],
                "office": office["office"],
                "region": office["region"],
                "timezone": office["timezone"],
                "currency": office["currency"],
                "consultant_count": office["consultants"],
                "market_maturity_index": office["market_maturity"],
            }
        )

    consultants = []
    for office in OFFICES:
        for index in range(office["consultants"]):
            seniority = rng.choices(["Associate", "Consultant", "Senior Consultant", "Partner"], [0.28, 0.36, 0.26, 0.10])[0]
            quota = {
                "Associate": 420000,
                "Consultant": 650000,
                "Senior Consultant": 880000,
                "Partner": 1180000,
            }[seniority]
            consultants.append(
                {
                    "consultant_id": f"{office['office_id']}_C{index + 1:02d}",
                    "office_id": office["office_id"],
                    "seniority": seniority,
                    "quarterly_quota_usd": round(quota * rng.uniform(0.88, 1.18), 0),
                    "book_of_clients": rng.randint(8, 26),
                }
            )

    monthly = []
    for month_index, month in enumerate(MONTHS):
        seasonality = [0.93, 0.98, 1.03, 1.02, 1.08, 1.14][month_index]
        for office in OFFICES:
            for unit in BUSINESS_UNITS:
                reqs = max(
                    2,
                    round(
                        unit["base_reqs"]
                        * office["market_maturity"]
                        * seasonality
                        * rng.uniform(0.78, 1.24)
                    ),
                )
                submissions = round(reqs * unit["submit_rate"] * rng.uniform(0.82, 1.14))
                interviews = round(submissions * unit["interview_rate"] * rng.uniform(0.85, 1.18))
                placements = max(0, round(interviews * unit["placement_rate"] * rng.uniform(0.68, 1.24)))
                client_count = max(1, round(reqs * rng.uniform(0.44, 0.72)))
                fee_usd = unit["fee_usd"] * rng.uniform(0.86, 1.18)
                revenue_usd = placements * fee_usd
                direct_cost_usd = revenue_usd * (1 - unit["gross_margin"] + rng.uniform(-0.035, 0.045))
                acquisition_spend_usd = max(18000, reqs * rng.uniform(1450, 3100) + client_count * rng.uniform(900, 1600))
                forecast_commit_usd = revenue_usd * rng.uniform(0.92, 1.18) + reqs * fee_usd * unit["placement_rate"] * rng.uniform(0.12, 0.24)
                days_to_revenue = clamp(
                    rng.gauss(54, 9)
                    + (0 if unit["business_unit"] == "AI Platform Enablement" else 8)
                    - (office["market_maturity"] - 1) * 22,
                    33,
                    91,
                )
                crm_completion = clamp(rng.gauss(0.91, 0.045) - (0.04 if office["office_id"] in {"OFF_TOKYO", "OFF_FRANKFURT"} else 0), 0.70, 0.99)
                duplicate_rate = clamp(rng.gauss(0.034, 0.012) + (0.018 if office["office_id"] in {"OFF_SEOUL", "OFF_TOKYO"} else 0), 0.006, 0.087)
                feedback_sla = clamp(rng.gauss(0.84, 0.07) - (0.05 if office["region"] == "APAC" else 0), 0.60, 0.97)
                monthly.append(
                    {
                        "month": month,
                        "office_id": office["office_id"],
                        "business_unit": unit["business_unit"],
                        "service_line": unit["service_line"],
                        "currency": office["currency"],
                        "open_requisitions": reqs,
                        "candidate_submissions": submissions,
                        "client_interviews": interviews,
                        "placements": placements,
                        "active_clients": client_count,
                        "revenue_local": local_amount(revenue_usd, office["currency"]),
                        "revenue_usd": round(revenue_usd, 0),
                        "direct_cost_usd": round(direct_cost_usd, 0),
                        "acquisition_spend_usd": round(acquisition_spend_usd, 0),
                        "forecast_commit_usd": round(forecast_commit_usd, 0),
                        "avg_days_to_revenue": round(days_to_revenue, 1),
                        "crm_completion_rate": round(crm_completion, 3),
                        "duplicate_profile_rate": round(duplicate_rate, 3),
                        "feedback_sla_rate": round(feedback_sla, 3),
                    }
                )

    quality_rows = []
    quality_checks = [
        "missing stage owner",
        "stale close date",
        "currency not normalized",
        "duplicate candidate profile",
        "late interview feedback",
        "unmapped source channel",
    ]
    for office in OFFICES:
        for check in quality_checks:
            sampled_rows = rng.randint(240, 1280)
            base_error = {
                "missing stage owner": 0.032,
                "stale close date": 0.045,
                "currency not normalized": 0.026,
                "duplicate candidate profile": 0.038,
                "late interview feedback": 0.071,
                "unmapped source channel": 0.029,
            }[check]
            regional_drag = 0.016 if office["region"] == "APAC" and check in {"late interview feedback", "duplicate candidate profile"} else 0
            errors = round(sampled_rows * clamp(rng.gauss(base_error + regional_drag, 0.012), 0.006, 0.12))
            quality_rows.append(
                {
                    "office_id": office["office_id"],
                    "office": office["office"],
                    "check_name": check,
                    "sampled_rows": sampled_rows,
                    "failed_rows": errors,
                    "failure_rate": round(errors / sampled_rows, 4),
                    "severity": "High" if errors / sampled_rows >= 0.07 else "Medium" if errors / sampled_rows >= 0.035 else "Watch",
                }
            )

    workflow_rows = []
    workflow_steps = [
        ("client intake", 0.72, 5.0),
        ("candidate recommendation", 0.83, 7.4),
        ("interview scheduling", 0.68, 9.1),
        ("feedback collection", 0.61, 12.5),
        ("offer and close", 0.77, 6.3),
        ("invoice handoff", 0.70, 4.8),
    ]
    for office in OFFICES:
        for step, automation, cycle_time in workflow_steps:
            manual_hours = clamp(rng.gauss((1 - automation) * 130, 18), 18, 92)
            rework_rate = clamp(rng.gauss(0.08 + (1 - automation) * 0.08, 0.025), 0.025, 0.22)
            workflow_rows.append(
                {
                    "office_id": office["office_id"],
                    "office": office["office"],
                    "workflow_step": step,
                    "automation_coverage": round(clamp(rng.gauss(automation, 0.055), 0.45, 0.94), 3),
                    "monthly_manual_hours": round(manual_hours, 1),
                    "avg_cycle_days": round(clamp(rng.gauss(cycle_time, 1.7), 2.2, 17.5), 1),
                    "rework_rate": round(rework_rate, 3),
                }
            )

    action_templates = [
        ("Standardize stage-owner required fields", "Data Governance", "Raise CRM completion and reduce ownerless pipeline records."),
        ("Create weekly consultant productivity digest", "Executive Reporting", "Move from manual partner updates to recurring business health review."),
        ("Add FX-normalized revenue validation", "Financial Controls", "Prevent mixed-currency leakage in global performance reporting."),
        ("Move feedback SLA exceptions into partner review", "Process Improvement", "Reduce time-to-revenue by shortening interview feedback loops."),
        ("Rebalance acquisition spend by service line ROI", "Financial Analysis", "Shift spend toward higher-margin service lines and offices."),
        ("Launch duplicate profile cleanup sprint", "Data Governance", "Improve candidate history continuity and recommendation quality."),
    ]
    recommended_actions = []
    for index, template in enumerate(action_templates, start=1):
        recommended_actions.append(
            {
                "action_id": f"ACT{index:03d}",
                "action": template[0],
                "action_type": template[1],
                "expected_outcome": template[2],
                "effort_hours": [22, 18, 28, 16, 24, 30][index - 1],
                "expected_quarterly_impact_usd": [188000, 142000, 210000, 165000, 235000, 121000][index - 1],
                "owner": ["Revenue Ops", "BI Analyst", "Finance Ops", "Recruiting Ops", "Sales Ops", "Data Steward"][index - 1],
                "status": ["Ready", "Ready", "In Review", "Ready", "Proposed", "In Review"][index - 1],
            }
        )

    write_csv(DATA_DIR / "offices.csv", offices, list(offices[0].keys()))
    write_csv(DATA_DIR / "consultants.csv", consultants, list(consultants[0].keys()))
    write_csv(DATA_DIR / "monthly_operations.csv", monthly, list(monthly[0].keys()))
    write_csv(DATA_DIR / "data_quality_audit.csv", quality_rows, list(quality_rows[0].keys()))
    write_csv(DATA_DIR / "workflow_audit.csv", workflow_rows, list(workflow_rows[0].keys()))
    write_csv(DATA_DIR / "recommended_actions.csv", recommended_actions, list(recommended_actions[0].keys()))

    return offices, consultants, monthly, quality_rows, workflow_rows, recommended_actions


def summarize(offices, consultants, monthly, quality_rows, workflow_rows, recommended_actions):
    office_lookup = {row["office_id"]: row for row in offices}
    consultant_count = {row["office_id"]: 0 for row in offices}
    for row in consultants:
        consultant_count[row["office_id"]] += 1

    q1_rows = [row for row in monthly if row["month"] >= "2026-01"]
    q4_rows = [row for row in monthly if row["month"] < "2026-01"]

    total_revenue = sum(float(row["revenue_usd"]) for row in q1_rows)
    total_cost = sum(float(row["direct_cost_usd"]) for row in q1_rows)
    total_spend = sum(float(row["acquisition_spend_usd"]) for row in q1_rows)
    total_profit = total_revenue - total_cost - total_spend
    forecast_commit = sum(float(row["forecast_commit_usd"]) for row in q1_rows)
    q4_revenue = sum(float(row["revenue_usd"]) for row in q4_rows)
    placements = sum(int(row["placements"]) for row in q1_rows)
    consultants_total = len(consultants)
    avg_days = sum(float(row["avg_days_to_revenue"]) * int(row["placements"]) for row in q1_rows) / max(placements, 1)
    avg_crm = sum(float(row["crm_completion_rate"]) for row in q1_rows) / len(q1_rows)
    cac = total_spend / max(placements, 1)
    consultant_productivity = placements / consultants_total
    revenue_growth = (total_revenue - q4_revenue) / max(q4_revenue, 1)

    office_rollup = {}
    for office in offices:
        rows = [row for row in q1_rows if row["office_id"] == office["office_id"]]
        revenue = sum(float(row["revenue_usd"]) for row in rows)
        cost = sum(float(row["direct_cost_usd"]) for row in rows)
        spend = sum(float(row["acquisition_spend_usd"]) for row in rows)
        placed = sum(int(row["placements"]) for row in rows)
        interviews = sum(int(row["client_interviews"]) for row in rows)
        reqs = sum(int(row["open_requisitions"]) for row in rows)
        crm = sum(float(row["crm_completion_rate"]) for row in rows) / len(rows)
        sla = sum(float(row["feedback_sla_rate"]) for row in rows) / len(rows)
        dtr = sum(float(row["avg_days_to_revenue"]) * int(row["placements"]) for row in rows) / max(placed, 1)
        office_profit = revenue - cost - spend
        health_score = (
            clamp((office_profit / max(revenue, 1)) * 100, 0, 80) * 0.35
            + clamp((placed / max(consultant_count[office["office_id"]], 1)) * 18, 0, 100) * 0.25
            + crm * 100 * 0.20
            + sla * 100 * 0.10
            + clamp(100 - dtr, 0, 100) * 0.10
        )
        office_rollup[office["office_id"]] = {
            "office_id": office["office_id"],
            "office": office["office"],
            "region": office["region"],
            "currency": office["currency"],
            "revenue_usd": round(revenue, 0),
            "profit_usd": round(office_profit, 0),
            "profit_margin": round(office_profit / max(revenue, 1), 3),
            "placements": placed,
            "open_requisitions": reqs,
            "interview_to_placement": round(placed / max(interviews, 1), 3),
            "consultant_productivity": round(placed / max(consultant_count[office["office_id"]], 1), 2),
            "avg_days_to_revenue": round(dtr, 1),
            "crm_completion_rate": round(crm, 3),
            "feedback_sla_rate": round(sla, 3),
            "health_score": round(health_score, 1),
        }

    unit_rollup = {}
    for unit in {row["business_unit"] for row in monthly}:
        rows = [row for row in q1_rows if row["business_unit"] == unit]
        revenue = sum(float(row["revenue_usd"]) for row in rows)
        cost = sum(float(row["direct_cost_usd"]) for row in rows)
        spend = sum(float(row["acquisition_spend_usd"]) for row in rows)
        placed = sum(int(row["placements"]) for row in rows)
        roi = (revenue - cost - spend) / max(spend, 1)
        unit_rollup[unit] = {
            "business_unit": unit,
            "revenue_usd": round(revenue, 0),
            "profit_usd": round(revenue - cost - spend, 0),
            "acquisition_spend_usd": round(spend, 0),
            "placements": placed,
            "roi": round(roi, 2),
            "forecast_commit_usd": round(sum(float(row["forecast_commit_usd"]) for row in rows), 0),
        }

    priority_rows = []
    for office_id, rollup in office_rollup.items():
        quality_failures = [row for row in quality_rows if row["office_id"] == office_id]
        workflow_failures = [row for row in workflow_rows if row["office_id"] == office_id]
        quality_gap = sum(float(row["failure_rate"]) for row in quality_failures) / len(quality_failures)
        manual_hours = sum(float(row["monthly_manual_hours"]) for row in workflow_failures)
        revenue_gap = max(0, forecast_commit / len(offices) - rollup["revenue_usd"])
        score = (
            revenue_gap / 65000
            + quality_gap * 190
            + manual_hours / 19
            + max(0, 64 - rollup["health_score"]) * 1.8
            + max(0, rollup["avg_days_to_revenue"] - 58) * 2.4
        )
        if quality_gap >= 0.055:
            next_move = "Audit CRM definitions and duplicate candidate logic"
        elif rollup["avg_days_to_revenue"] >= 62:
            next_move = "Compress feedback SLA and close handoff"
        elif rollup["profit_margin"] < 0.30:
            next_move = "Rebalance acquisition spend and consultant capacity"
        else:
            next_move = "Monitor in quarterly business review"
        priority_rows.append(
            {
                "office_id": office_id,
                "office": rollup["office"],
                "region": rollup["region"],
                "priority_score": round(score, 1),
                "health_score": rollup["health_score"],
                "revenue_usd": rollup["revenue_usd"],
                "profit_margin": rollup["profit_margin"],
                "quality_gap": round(quality_gap, 3),
                "manual_hours": round(manual_hours, 1),
                "avg_days_to_revenue": rollup["avg_days_to_revenue"],
                "next_move": next_move,
            }
        )

    governance_queue = []
    for row in quality_rows:
        impact = float(row["failure_rate"]) * int(row["sampled_rows"]) * 900
        governance_queue.append(
            {
                "office": row["office"],
                "check_name": row["check_name"],
                "failure_rate": row["failure_rate"],
                "failed_rows": row["failed_rows"],
                "severity": row["severity"],
                "estimated_quarterly_risk_usd": round(impact, 0),
            }
        )

    forecast_rows = []
    for unit in unit_rollup.values():
        commit = unit["forecast_commit_usd"]
        base = unit["revenue_usd"]
        weighted_forecast = base * 0.42 + commit * 0.58
        low = weighted_forecast * 0.89
        high = weighted_forecast * 1.11
        forecast_rows.append(
            {
                "business_unit": unit["business_unit"],
                "q1_revenue_usd": unit["revenue_usd"],
                "weighted_forecast_usd": round(weighted_forecast, 0),
                "low_case_usd": round(low, 0),
                "high_case_usd": round(high, 0),
                "roi": unit["roi"],
                "recommended_action": "Increase capacity" if unit["roi"] >= 3.0 else "Tighten spend" if unit["roi"] < 1.7 else "Protect margin",
            }
        )

    priority_rows.sort(key=lambda row: row["priority_score"], reverse=True)
    governance_queue.sort(key=lambda row: float(row["failure_rate"]), reverse=True)
    forecast_rows.sort(key=lambda row: row["weighted_forecast_usd"], reverse=True)

    summary = {
        "generated_at": "2026-05-19",
        "headline_metrics": {
            "q1_revenue_usd": round(total_revenue, 0),
            "q1_profit_usd": round(total_profit, 0),
            "profit_margin": round(total_profit / max(total_revenue, 1), 3),
            "quarterly_growth": round(revenue_growth, 3),
            "forecast_commit_usd": round(forecast_commit, 0),
            "consultant_productivity": round(consultant_productivity, 2),
            "time_to_revenue_days": round(avg_days, 1),
            "client_acquisition_cost_usd": round(cac, 0),
            "crm_completion_rate": round(avg_crm, 3),
        },
        "office_rollup": sorted(office_rollup.values(), key=lambda row: row["health_score"]),
        "business_unit_rollup": sorted(unit_rollup.values(), key=lambda row: row["roi"], reverse=True),
        "priority_queue": priority_rows,
        "forecast": forecast_rows,
        "governance_queue": governance_queue[:12],
        "recommended_actions": recommended_actions,
    }

    write_csv(OUTPUT_DIR / "priority_queue.csv", priority_rows, list(priority_rows[0].keys()))
    write_csv(OUTPUT_DIR / "forecast_by_business_unit.csv", forecast_rows, list(forecast_rows[0].keys()))
    write_csv(OUTPUT_DIR / "governance_queue.csv", governance_queue, list(governance_queue[0].keys()))
    with (OUTPUT_DIR / "summary.json").open("w") as handle:
        json.dump(summary, handle, indent=2)

    return summary


def write_analysis_docs(summary):
    metrics = summary["headline_metrics"]
    weakest = summary["priority_queue"][0]
    best_unit = summary["business_unit_rollup"][0]
    governance = summary["governance_queue"][0]

    executive = f"""# Executive Findings

## What I analyzed

I modeled a synthetic global recruiting and HR consulting operation across seven offices, five service lines, 56 consultants, six months of funnel economics, workflow audits, and CRM data-quality checks.

## Findings

- Q1 modeled revenue is ${metrics['q1_revenue_usd']:,.0f} with {metrics['profit_margin']:.1%} operating margin after direct cost and acquisition spend.
- Consultant productivity is {metrics['consultant_productivity']:.2f} placements per consultant for the quarter, with average time-to-revenue of {metrics['time_to_revenue_days']:.1f} days.
- The highest-priority office is {weakest['office']} because its priority score combines revenue gap, manual workflow hours, data quality risk, and time-to-revenue drag.
- The strongest business-unit ROI is {best_unit['business_unit']} at {best_unit['roi']:.2f}x acquisition spend.
- The largest data governance risk is {governance['check_name']} in {governance['office']} at {float(governance['failure_rate']):.1%} failure rate.

## Recommendation

Use the command center as the weekly business health artifact for leadership. First standardize CRM logging and FX-normalized revenue checks, then rebalance acquisition spend toward service lines with stronger ROI and cleaner funnel conversion.
"""

    plan = """# Analysis Plan

## Business Questions

1. Which offices and service lines are creating profitable growth?
2. Where are sales and recruiting workflow gaps slowing time-to-revenue?
3. Which CRM data-quality failures weaken executive reporting?
4. Which actions should leadership fund before the next quarterly business review?

## Method

1. Build a synthetic operating dataset at office, service line, consultant, and monthly funnel grain.
2. Normalize all revenue to USD while preserving local-currency fields for auditability.
3. Calculate business health metrics: consultant productivity, time-to-revenue, client acquisition cost, CRM completion, feedback SLA, margin, and ROI.
4. Produce a quarterly forecast using realized revenue and current forecast commit.
5. Rank offices and data-quality checks using revenue gap, workflow drag, CRM failure rate, and forecast risk.
"""

    sql = """-- Executive business health by office
select
  o.office,
  o.region,
  sum(m.revenue_usd) as revenue_usd,
  sum(m.revenue_usd - m.direct_cost_usd - m.acquisition_spend_usd) as operating_profit_usd,
  sum(m.placements) / nullif(max(o.consultant_count), 0) as placements_per_consultant,
  avg(m.avg_days_to_revenue) as avg_days_to_revenue,
  avg(m.crm_completion_rate) as crm_completion_rate
from monthly_operations m
join offices o on m.office_id = o.office_id
where m.month between '2026-01' and '2026-03'
group by 1, 2
order by operating_profit_usd desc;

-- Business-unit ROI and forecast coverage
select
  business_unit,
  sum(revenue_usd) as q1_revenue_usd,
  sum(revenue_usd - direct_cost_usd - acquisition_spend_usd) as q1_profit_usd,
  sum(revenue_usd - direct_cost_usd - acquisition_spend_usd)
    / nullif(sum(acquisition_spend_usd), 0) as acquisition_roi,
  sum(forecast_commit_usd) / nullif(sum(revenue_usd), 0) as commit_coverage
from monthly_operations
where month between '2026-01' and '2026-03'
group by 1
order by acquisition_roi desc;

-- CRM governance exceptions requiring regional follow-up
select
  office,
  check_name,
  sampled_rows,
  failed_rows,
  failed_rows * 1.0 / nullif(sampled_rows, 0) as failure_rate,
  severity
from data_quality_audit
where severity in ('High', 'Medium')
order by failure_rate desc;

-- Workflow steps with avoidable manual effort
select
  office,
  workflow_step,
  avg(automation_coverage) as automation_coverage,
  sum(monthly_manual_hours) as monthly_manual_hours,
  avg(rework_rate) as rework_rate
from workflow_audit
group by 1, 2
having sum(monthly_manual_hours) > 55
order by monthly_manual_hours desc;
"""

    data_readme = """# Data Notes

All files in this folder are synthetic and generated by `scripts/score_operating_data.py`. The data is structured to resemble the operating systems a global recruiting and HR consulting firm would use for sales, recruiting delivery, financial reporting, and CRM governance.

The model includes regional offices, consultants, monthly funnel metrics, local currencies, forecast commits, workflow audits, data-quality checks, and recommended actions. It should be treated as a portfolio-safe simulation, not as real company performance.
"""

    dictionary = """# Data Dictionary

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
"""

    (ROOT / "analysis" / "executive_findings.md").write_text(executive)
    (ROOT / "analysis" / "analysis_plan.md").write_text(plan)
    (ROOT / "analysis" / "sql_checks.sql").write_text(sql)
    (DATA_DIR / "README.md").write_text(data_readme)
    (ROOT / "data_dictionary.md").write_text(dictionary)


def main():
    offices, consultants, monthly, quality_rows, workflow_rows, recommended_actions = generate_data()
    summary = summarize(offices, consultants, monthly, quality_rows, workflow_rows, recommended_actions)
    write_analysis_docs(summary)
    metrics = summary["headline_metrics"]
    print(f"Q1 revenue: ${metrics['q1_revenue_usd']:,.0f}")
    print(f"Operating margin: {metrics['profit_margin']:.1%}")
    print(f"Consultant productivity: {metrics['consultant_productivity']:.2f} placements per consultant")
    print(f"Top priority office: {summary['priority_queue'][0]['office']}")


if __name__ == "__main__":
    main()
