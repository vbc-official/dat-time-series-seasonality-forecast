#!/usr/bin/env node
"use strict";

const fs = require("fs");
const path = require("path");

const SKILL_SPEC = {
  "id": "211",
  "slug": "dat-time-series-seasonality-forecast",
  "title": "Time-Series Decomposition, Seasonality, and Baseline Forecasting",
  "description": "Decomposes business time series into trend, seasonal, and residual components, evaluates stationarity, and builds interpretable baseline forecasts with backtested prediction intervals.",
  "category": "Data Analytics & Spreadsheets",
  "language": "en",
  "nd30Compliant": false,
  "inputsRequired": [
    {
      "field": "Time-Series Table",
      "detail": "Regularly spaced date/timestamp column and numeric target metric."
    },
    {
      "field": "Forecast Horizon",
      "detail": "Number of future periods to predict (e.g., next 12 weeks or 6 months)."
    },
    {
      "field": "Known Calendar Events",
      "detail": "Holidays, major promotions, price changes, or outage dates."
    },
    {
      "field": "Evaluation Metric",
      "detail": "Preferred error metric (MAE, RMSE, sMAPE, or WAPE for intermittent/zero-heavy series)."
    }
  ],
  "workflowSteps": [
    {
      "stepTitle": "Audit Continuity and Calendar Alignment",
      "actions": [
        "Verify regular time intervals with zero missing dates (fill explicit zeros or interpolate missing days appropriately).",
        "Flag one-off structural breaks (COVID shock, site outage, promo spike) so they do not distort seasonal factors."
      ]
    },
    {
      "stepTitle": "Decompose Trend and Seasonality",
      "actions": [
        "Apply STL (Seasonal-Trend decomposition using Loess) with additive or multiplicative mode depending on whether seasonal amplitude scales with level.",
        "Inspect residuals for remaining autocorrelation or unmodeled calendar effects."
      ]
    },
    {
      "stepTitle": "Build Seasonal Naive and Baseline Models",
      "actions": [
        "Compute Seasonal Naive (y_hat[t] = y[t - m]) as the minimum-bar benchmark.",
        "Fit interpretable baseline models (Holt-Winters ETS, SARIMA, or Prophet with holiday regressors)."
      ]
    },
    {
      "stepTitle": "Run Rolling-Origin Backtesting",
      "actions": [
        "Evaluate forecasts across multiple historical cutoff dates (e.g., 4-6 rolling windows matching the target horizon).",
        "Compare WAPE, MAE, and RMSE across models and check bias (mean error) to ensure no systematic over/under-forecasting."
      ]
    },
    {
      "stepTitle": "Generate Forecast with Uncertainty Bands",
      "actions": [
        "Produce point forecasts plus 80% and 95% prediction intervals for the required horizon.",
        "Document key assumptions and calendar events that could invalidate the forecast."
      ]
    }
  ],
  "rules": [
    "WAPE (Weighted Absolute Percentage Error) = SUM(|y_t - y_hat_t|) / SUM(|y_t|); preferred over MAPE when values near zero exist.",
    "Multiplicative Decomposition: Y_t = Trend_t * Seasonal_t * Residual_t (use when seasonal swing grows with trend).",
    "Forecast Bias = MEAN(y_hat_t - y_t); persistent non-zero bias requires model recalibration."
  ],
  "pitfalls": [
    "Using random k-fold cross-validation on time series, leaking future data into training.",
    "Computing MAPE on series containing zeros, producing division-by-zero or infinite errors.",
    "Comparing month-over-month totals without adjusting for 28-day vs 31-day months or number of weekends."
  ],
  "checklist": [
    "Cleaned, gap-free time series with documented outlier/event annotations.",
    "STL decomposition summary (trend direction, seasonal peak/trough periods, residual diagnostics).",
    "Rolling-origin backtest table comparing Seasonal Naive vs candidate models (WAPE, MAE, Bias).",
    "Forecast table with point estimates and 80%/95% prediction intervals."
  ]
};

function buildTemplate() {
  const tpl = {};
  for (const item of SKILL_SPEC.inputsRequired) {
    tpl[item.field] = "";
  }
  return tpl;
}

function validateInput(payload) {
  const present = [];
  const missing = [];
  for (const item of SKILL_SPEC.inputsRequired) {
    const val = payload[item.field];
    if (val === undefined || val === null || String(val).trim() === "") missing.push(item.field);
    else present.push(item.field);
  }
  const total = SKILL_SPEC.inputsRequired.length;
  const score = total > 0 ? Math.round((present.length / total) * 1000) / 10 : 100;
  return { slug: SKILL_SPEC.slug, ready: missing.length === 0, readinessPercent: score, presentFields: present, missingFields: missing };
}

function main() {
  const args = process.argv.slice(2);
  const tplIdx = args.indexOf("--template");
  if (tplIdx !== -1 && args[tplIdx + 1]) {
    const target = path.resolve(args[tplIdx + 1]);
    fs.writeFileSync(target, JSON.stringify(buildTemplate(), null, 2) + "\n", "utf8");
    console.log("Created template:", target);
    return;
  }
  const valIdx = args.indexOf("--validate");
  if (valIdx !== -1 && args[valIdx + 1]) {
    const result = validateInput(JSON.parse(fs.readFileSync(path.resolve(args[valIdx + 1]), "utf8")));
    console.log(JSON.stringify(result, null, 2));
    if (!result.ready) process.exitCode = 2;
    return;
  }
  if (args.includes("--checklist")) {
    SKILL_SPEC.checklist.forEach((item, i) => console.log(`${i + 1}. [ ] ${item}`));
    return;
  }
  console.log(JSON.stringify({
    id: SKILL_SPEC.id,
    slug: SKILL_SPEC.slug,
    title: SKILL_SPEC.title,
    category: SKILL_SPEC.category,
    requiredFields: SKILL_SPEC.inputsRequired.map((x) => x.field),
  }, null, 2));
}

if (require.main === module) {
  main();
}

module.exports = { SKILL_SPEC, buildTemplate, validateInput };
