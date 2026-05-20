const currency = new Intl.NumberFormat("en-US", {
  style: "currency",
  currency: "USD",
  maximumFractionDigits: 0,
});

const number = new Intl.NumberFormat("en-US", {
  maximumFractionDigits: 1,
});

function pct(value) {
  return `${number.format(value * 100)}%`;
}

function money(value) {
  if (Math.abs(value) >= 1000000) return `$${number.format(value / 1000000)}M`;
  return currency.format(value);
}

function rowRisk(score) {
  if (score >= 60) return "risk-high";
  if (score >= 45) return "risk-medium";
  return "";
}

function bar(label, value, max, modifier = "") {
  const width = Math.max(4, Math.min(100, (value / max) * 100));
  return `
    <div class="bar-row">
      <div class="bar-label"><span>${label}</span><span>${number.format(value)}</span></div>
      <div class="bar-track"><div class="bar-fill ${modifier}" style="width:${width}%"></div></div>
    </div>
  `;
}

function renderMetrics(metrics) {
  const cards = [
    ["Q1 revenue", money(metrics.q1_revenue_usd), `${pct(metrics.quarterly_growth)} growth`],
    ["Operating margin", pct(metrics.profit_margin), `${money(metrics.q1_profit_usd)} profit`],
    ["Productivity", number.format(metrics.consultant_productivity), "placements per consultant"],
    ["Time-to-revenue", number.format(metrics.time_to_revenue_days), "average days"],
    ["CRM completion", pct(metrics.crm_completion_rate), `${currency.format(metrics.client_acquisition_cost_usd)} CAC`],
  ];

  document.querySelector("#metricGrid").innerHTML = cards
    .map(([label, value, detail]) => `
      <article class="metric-card">
        <span>${label}</span>
        <strong>${value}</strong>
        <em>${detail}</em>
      </article>
    `)
    .join("");
}

function renderOfficeQueue(summary) {
  const rows = summary.priority_queue.slice(0, 7);
  document.querySelector("#officeQueue").innerHTML = `
    <table>
      <thead>
        <tr>
          <th>Office</th>
          <th>Priority</th>
          <th>Revenue</th>
          <th>Margin</th>
          <th>Next move</th>
        </tr>
      </thead>
      <tbody>
        ${rows
          .map((row) => `
            <tr>
              <td><strong>${row.office}</strong><br><span>${row.region}</span></td>
              <td class="number ${rowRisk(row.priority_score)}">${number.format(row.priority_score)}</td>
              <td class="number">${money(row.revenue_usd)}</td>
              <td class="number">${pct(row.profit_margin)}</td>
              <td>${row.next_move}</td>
            </tr>
          `)
          .join("")}
      </tbody>
    </table>
  `;

  const maxHealth = 100;
  document.querySelector("#healthBars").innerHTML = summary.office_rollup
    .slice(0, 7)
    .map((row) => bar(row.office, row.health_score, maxHealth, row.health_score < 60 ? "gold" : ""))
    .join("");
}

function renderForecast(summary) {
  const maxForecast = Math.max(...summary.forecast.map((row) => row.high_case_usd));
  document.querySelector("#forecastTable").innerHTML = `
    <table>
      <thead>
        <tr>
          <th>Business unit</th>
          <th>Q1 actual</th>
          <th>Weighted forecast</th>
          <th>Range</th>
          <th>Action</th>
        </tr>
      </thead>
      <tbody>
        ${summary.forecast
          .map((row) => `
            <tr>
              <td><strong>${row.business_unit}</strong><br><span>ROI ${number.format(row.roi)}x</span></td>
              <td class="number">${money(row.q1_revenue_usd)}</td>
              <td class="number">${money(row.weighted_forecast_usd)}</td>
              <td>${money(row.low_case_usd)} to ${money(row.high_case_usd)}</td>
              <td>${row.recommended_action}</td>
            </tr>
          `)
          .join("")}
      </tbody>
    </table>
  `;

  document.querySelector("#roiBars").innerHTML = summary.forecast
    .map((row) => bar(row.business_unit, row.weighted_forecast_usd / 1000000, maxForecast / 1000000, "blue"))
    .join("");

  document.querySelector("#actionStrip").innerHTML = summary.recommended_actions
    .slice(0, 3)
    .map((row) => `
      <article class="action-card">
        <span>${row.action_type}</span>
        <h3>${row.action}</h3>
        <p>${row.expected_outcome}</p>
      </article>
    `)
    .join("");
}

function renderGovernance(summary) {
  document.querySelector("#governanceTable").innerHTML = `
    <table>
      <thead>
        <tr>
          <th>Office</th>
          <th>Check</th>
          <th>Failure rate</th>
          <th>Failed rows</th>
          <th>Severity</th>
        </tr>
      </thead>
      <tbody>
        ${summary.governance_queue
          .slice(0, 9)
          .map((row) => `
            <tr>
              <td><strong>${row.office}</strong></td>
              <td>${row.check_name}</td>
              <td class="number ${Number(row.failure_rate) >= 0.07 ? "risk-high" : "risk-medium"}">${pct(Number(row.failure_rate))}</td>
              <td class="number">${row.failed_rows}</td>
              <td>${row.severity}</td>
            </tr>
          `)
          .join("")}
      </tbody>
    </table>
  `;

  document.querySelector("#governanceActions").innerHTML = summary.recommended_actions
    .filter((row) => row.action_type.includes("Governance") || row.action_type.includes("Controls") || row.action_type.includes("Process"))
    .map((row) => `
      <div class="control-item">
        <b>${row.action}</b>
        <span>${row.expected_outcome} Impact: ${money(row.expected_quarterly_impact_usd)}.</span>
      </div>
    `)
    .join("");
}

function wireTabs() {
  document.querySelectorAll(".tabs button").forEach((button) => {
    button.addEventListener("click", () => {
      activateView(button.dataset.view);
    });
  });
}

function activateView(view) {
  const target = document.querySelector(`.tabs button[data-view="${view}"]`);
  if (!target) return;
  document.querySelectorAll(".tabs button").forEach((item) => item.classList.remove("active"));
  document.querySelectorAll(".view").forEach((item) => item.classList.remove("active"));
  target.classList.add("active");
  document.querySelector(`#${view}View`).classList.add("active");
}

async function init() {
  const response = await fetch("analysis/outputs/summary.json");
  const summary = await response.json();
  renderMetrics(summary.headline_metrics);
  renderOfficeQueue(summary);
  renderForecast(summary);
  renderGovernance(summary);
  wireTabs();
  activateView(new URLSearchParams(window.location.search).get("view") || "executive");
}

init();
