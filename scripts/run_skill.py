#!/usr/bin/env python3
"""Python runner and input validator for dat-time-series-seasonality-forecast."""

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Dict, List

SKILL_SPEC: Dict[str, Any] = json.loads(r"""{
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
}""")


def build_template() -> Dict[str, str]:
    """Create starter JSON keyed by every required field."""
    return {item["field"]: "" for item in SKILL_SPEC["inputsRequired"]}


def validate_payload(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Validate input JSON against required fields."""
    missing: List[str] = []
    present: List[str] = []
    for item in SKILL_SPEC["inputsRequired"]:
        field = item["field"]
        val = payload.get(field)
        if val is None or (isinstance(val, str) and not val.strip()):
            missing.append(field)
        else:
            present.append(field)
    total = len(SKILL_SPEC["inputsRequired"])
    score = round((len(present) / total) * 100, 1) if total else 100.0
    return {
        "skill": SKILL_SPEC["slug"],
        "ready": len(missing) == 0,
        "readinessPercent": score,
        "presentFields": present,
        "missingFields": missing,
    }


def render_runbook(payload: Dict[str, Any]) -> str:
    """Render structured Markdown runbook from supplied inputs."""
    lines = [
        f"# Runbook: [{SKILL_SPEC['id']}] {SKILL_SPEC['title']}",
        f"- Category: {SKILL_SPEC['category']}",
        "",
        "## Provided Inputs",
    ]
    for item in SKILL_SPEC["inputsRequired"]:
        field = item["field"]
        lines.append(f"- **{field}**: {payload.get(field, '<missing>')}")
    lines.append("")
    lines.append("## Workflow Steps")
    for idx, step in enumerate(SKILL_SPEC["workflowSteps"], start=1):
        lines.append(f"{idx}. **{step['stepTitle']}**")
        for act in step["actions"]:
            lines.append(f"   - {act}")
    lines.append("")
    lines.append("## Checklist")
    for chk in SKILL_SPEC["checklist"]:
        lines.append(f"- [ ] {chk}")
    return "\n".join(lines)


def export_markdown_report(payload: Dict[str, Any], out_path: Path) -> None:
    """Write a complete Markdown audit and checklist report to disk."""
    validation = validate_payload(payload)
    sections = [
        render_runbook(payload),
        "",
        "## Readiness Assessment",
        f"- Ready: {validation['ready']}",
        f"- Readiness Score: {validation['readinessPercent']}%",
        f"- Missing Fields: {', '.join(validation['missingFields']) or 'None'}",
        "",
        "## Key Rules & Guardrails",
    ]
    for rule in SKILL_SPEC["rules"]:
        sections.append(f"- {rule}")
    sections.append("")
    sections.append("## Common Pitfalls")
    for pitfall in SKILL_SPEC["pitfalls"]:
        sections.append(f"- {pitfall}")
    out_path.write_text("\n".join(sections) + "\n", encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description=f"Runner for {SKILL_SPEC['slug']}")
    parser.add_argument("--info", action="store_true")
    parser.add_argument("--checklist", action="store_true")
    parser.add_argument("--template", metavar="FILE")
    parser.add_argument("--validate", metavar="FILE")
    parser.add_argument("--runbook", metavar="FILE")
    args = parser.parse_args()

    if args.template:
        out_path = Path(args.template)
        out_path.write_text(json.dumps(build_template(), indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"Wrote starter input template to {out_path}")
        return 0
    if args.validate:
        data = json.loads(Path(args.validate).read_text(encoding="utf-8"))
        report = validate_payload(data)
        print(json.dumps(report, indent=2, ensure_ascii=False))
        return 0 if report["ready"] else 2
    if args.runbook:
        data = json.loads(Path(args.runbook).read_text(encoding="utf-8"))
        print(render_runbook(data))
        return 0
    if args.checklist:
        for idx, chk in enumerate(SKILL_SPEC["checklist"], start=1):
            print(f"{idx}. [ ] {chk}")
        return 0

    print(json.dumps({
        "id": SKILL_SPEC["id"],
        "slug": SKILL_SPEC["slug"],
        "title": SKILL_SPEC["title"],
        "category": SKILL_SPEC["category"],
        "requiredInputCount": len(SKILL_SPEC["inputsRequired"]),
        "workflowStepCount": len(SKILL_SPEC["workflowSteps"]),
    }, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
