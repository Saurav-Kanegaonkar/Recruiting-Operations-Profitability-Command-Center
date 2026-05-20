-- Executive business health by office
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
