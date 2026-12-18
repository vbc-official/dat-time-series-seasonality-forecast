#!/usr/bin/env bash
set -euo pipefail

SKILL_ID="211"
SKILL_SLUG="dat-time-series-seasonality-forecast"
REPO_URL="https://github.com/vbc-official/dat-time-series-seasonality-forecast.git"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

show_help() {
  cat <<EOF
Usage: bash scripts/quickstart.sh [--info | --inputs | --checklist | --template FILE | --validate FILE | --install DIR]
Skill: [${SKILL_ID}] ${SKILL_SLUG}
EOF
}

show_info() {
  printf 'Skill ID: %s\n' "${SKILL_ID}"
  printf 'Slug:     %s\n' "${SKILL_SLUG}"
  printf 'Repo:     %s\n' "${REPO_URL}"
}

show_inputs() {
  printf 'Required inputs for %s:\n' "${SKILL_SLUG}"
  printf '  - %s: %s\n' "Time-Series Table" "Regularly spaced date/timestamp column and numeric target metric."
  printf '  - %s: %s\n' "Forecast Horizon" "Number of future periods to predict (e.g., next 12 weeks or 6 months)."
  printf '  - %s: %s\n' "Known Calendar Events" "Holidays, major promotions, price changes, or outage dates."
  printf '  - %s: %s\n' "Evaluation Metric" "Preferred error metric (MAE, RMSE, sMAPE, or WAPE for intermittent/zero-heavy series)."
}

show_checklist() {
  printf 'Verification checklist for %s:\n' "${SKILL_SLUG}"
  printf '%s\n' "1. [ ] Cleaned, gap-free time series with documented outlier/event annotations."
  printf '%s\n' "2. [ ] STL decomposition summary (trend direction, seasonal peak/trough periods, residual diagnostics)."
  printf '%s\n' "3. [ ] Rolling-origin backtest table comparing Seasonal Naive vs candidate models (WAPE, MAE, Bias)."
  printf '%s\n' "4. [ ] Forecast table with point estimates and 80%/95% prediction intervals."
}

MODE="${1:---info}"
case "${MODE}" in
  --help|-h) show_help ;;
  --info) show_info ;;
  --inputs) show_inputs ;;
  --checklist) show_checklist ;;
  --template)
    OUT_FILE="${2:-input-template.json}"
    if command -v python >/dev/null 2>&1; then python "${SCRIPT_DIR}/run_skill.py" --template "${OUT_FILE}"; else node "${SCRIPT_DIR}/validate_skill.js" --template "${OUT_FILE}"; fi
    ;;
  --validate)
    IN_FILE="${2:?Missing input JSON file path}"
    if command -v python >/dev/null 2>&1; then python "${SCRIPT_DIR}/run_skill.py" --validate "${IN_FILE}"; else node "${SCRIPT_DIR}/validate_skill.js" --validate "${IN_FILE}"; fi
    ;;
  --install)
    TARGET_DIR="${2:-.agents/skills/${SKILL_SLUG}}"
    git clone "${REPO_URL}" "${TARGET_DIR}"
    ;;
  *)
    show_help
    exit 1
    ;;
esac
