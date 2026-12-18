# Time-Series Decomposition, Seasonality, and Baseline Forecasting (Phân rã chuỗi thời gian, tính mùa vụ và dự báo cơ sở)

> **Category / Danh mục:** Data Analytics & Spreadsheets | **Repository:** `vbc-official/dat-time-series-seasonality-forecast` | **License:** MIT

- **EN:** Decomposes business time series into trend, seasonal, and residual components, evaluates stationarity, and builds interpretable baseline forecasts with backtested prediction intervals.
- **VI:** **Phân rã chuỗi thời gian, tính mùa vụ và dự báo cơ sở** - Phân rã chuỗi thời gian kinh doanh thành xu hướng, mùa vụ và phần dư, kiểm tra tính dừng và xây dựng mô hình dự báo cơ sở dễ giải thích kèm khoảng tin cậy đã backtest.

---

## 1. Overview & Core Capabilities / Tổng quan & Chức năng

This bilingual SEO skill equips AI agents and practitioners with a complete, repeatable execution workflow for **Time-Series Decomposition, Seasonality, and Baseline Forecasting** (**Phân rã chuỗi thời gian, tính mùa vụ và dự báo cơ sở**):
1. **Input Schema Enforcement / Kiểm tra đầu vào:** Validates 4 required input fields before execution begins.
2. **Structured 5-Step Workflow / Quy trình 5 bước chuẩn:** Guides execution from discovery and standards checks through final deliverable generation.
3. **Guardrails & Quality Gate / Kiểm soát chất lượng:** Enforces domain rules, highlights common failure modes, and provides a 4-item verification checklist.

## 2. When to Use & Sample Prompts / Khi nào sử dụng & Câu lệnh mẫu

- Forecasting weekly or monthly revenue, order volume, support tickets, or inventory demand.
- Separating true underlying growth from predictable seasonal peaks (holidays, weekends, end-of-quarter).
- Establishing an honest benchmark (Seasonal Naive, ETS, Prophet/SARIMA) before investing in complex ML.

**Sample Prompts (EN / VI):**
- *"Use `dat-time-series-seasonality-forecast` to execute Time-Series Decomposition, Seasonality, and Baseline Forecasting for my current project."*
- *"Áp dụng skill `dat-time-series-seasonality-forecast` (Phân rã chuỗi thời gian, tính mùa vụ và dự báo cơ sở) cho dự án hiện tại và xuất checklist nghiệm thu."*
- *"Generate the required input template and verification checklist for Time-Series Decomposition, Seasonality, and Baseline Forecasting."*

## 3. Core Principles & Standards / Nguyên tắc & Tiêu chuẩn

- Always evaluate forecasts using rolling-origin (time-series) cross-validation, never random train/test splits.
- Benchmark every model against a simple Seasonal Naive baseline; if a complex model cannot beat it, do not ship it.
- Report point forecasts alongside prediction intervals (e.g., 80% and 95% bands) and error metrics (MAPE/sMAPE/MAE/RMSE).

## 4. Required Inputs / Dữ liệu đầu vào

| Input Field | Requirement & Format |
| :--- | :--- |
| **Time-Series Table** | Regularly spaced date/timestamp column and numeric target metric. |
| **Forecast Horizon** | Number of future periods to predict (e.g., next 12 weeks or 6 months). |
| **Known Calendar Events** | Holidays, major promotions, price changes, or outage dates. |
| **Evaluation Metric** | Preferred error metric (MAE, RMSE, sMAPE, or WAPE for intermittent/zero-heavy series). |

**Sample JSON Payload (`input.json`):**
```json
{
  "Time-Series Table": "<Regularly spaced date/timestamp column and numer>",
  "Forecast Horizon": "<Number of future periods to predict (e.g., next >",
  "Known Calendar Events": "<Holidays, major promotions, price changes, or ou>",
  "Evaluation Metric": "<Preferred error metric (MAE, RMSE, sMAPE, or WAP>"
}
```

## 5. Step-by-Step Workflow / Quy trình thực hiện từng bước

### Step 1: Audit Continuity and Calendar Alignment
  - Verify regular time intervals with zero missing dates (fill explicit zeros or interpolate missing days appropriately).
  - Flag one-off structural breaks (COVID shock, site outage, promo spike) so they do not distort seasonal factors.

### Step 2: Decompose Trend and Seasonality
  - Apply STL (Seasonal-Trend decomposition using Loess) with additive or multiplicative mode depending on whether seasonal amplitude scales with level.
  - Inspect residuals for remaining autocorrelation or unmodeled calendar effects.

### Step 3: Build Seasonal Naive and Baseline Models
  - Compute Seasonal Naive (y_hat[t] = y[t - m]) as the minimum-bar benchmark.
  - Fit interpretable baseline models (Holt-Winters ETS, SARIMA, or Prophet with holiday regressors).

### Step 4: Run Rolling-Origin Backtesting
  - Evaluate forecasts across multiple historical cutoff dates (e.g., 4-6 rolling windows matching the target horizon).
  - Compare WAPE, MAE, and RMSE across models and check bias (mean error) to ensure no systematic over/under-forecasting.

### Step 5: Generate Forecast with Uncertainty Bands
  - Produce point forecasts plus 80% and 95% prediction intervals for the required horizon.
  - Document key assumptions and calendar events that could invalidate the forecast.

## 6. Rules, Formulas & Guardrails / Quy tắc & Định mức kiểm soát

- WAPE (Weighted Absolute Percentage Error) = SUM(|y_t - y_hat_t|) / SUM(|y_t|); preferred over MAPE when values near zero exist.
- Multiplicative Decomposition: Y_t = Trend_t * Seasonal_t * Residual_t (use when seasonal swing grows with trend).
- Forecast Bias = MEAN(y_hat_t - y_t); persistent non-zero bias requires model recalibration.

## 7. Common Pitfalls & Verification Checklist / Lỗi thường gặp & Checklist nghiệm thu

### Common Pitfalls to Avoid
- [!] Using random k-fold cross-validation on time series, leaking future data into training.
- [!] Computing MAPE on series containing zeros, producing division-by-zero or infinite errors.
- [!] Comparing month-over-month totals without adjusting for 28-day vs 31-day months or number of weekends.

### Verification Checklist
- [ ] Cleaned, gap-free time series with documented outlier/event annotations.
- [ ] STL decomposition summary (trend direction, seasonal peak/trough periods, residual diagnostics).
- [ ] Rolling-origin backtest table comparing Seasonal Naive vs candidate models (WAPE, MAE, Bias).
- [ ] Forecast table with point estimates and 80%/95% prediction intervals.

## 8. Installation & Repository Layout / Hướng dẫn Cài đặt & Cấu trúc Kho

### Quick Install / Cài đặt nhanh
```bash
git clone https://github.com/vbc-official/dat-time-series-seasonality-forecast.git
```

- **Antigravity Plugin:** Copy this repository into `%USERPROFILE%\.gemini\config\plugins\dat-time-series-seasonality-forecast` (Windows) or `~/.gemini/config/plugins/dat-time-series-seasonality-forecast` (macOS/Linux).
- **Standalone Skill (Antigravity / Claude Code / Codex / Cursor / Gemini CLI):** Copy `skills/dat-time-series-seasonality-forecast/` into `.agents/skills/dat-time-series-seasonality-forecast` or `.claude/skills/dat-time-series-seasonality-forecast`.

### Repository Layout / Cấu trúc tệp
```text
dat-time-series-seasonality-forecast/
├── SKILL.md                              # Bilingual EN/VI agent instruction specification
├── skills/dat-time-series-seasonality-forecast/SKILL.md         # Plugin-compatible skill path
├── plugin.json                           # Antigravity plugin manifest
├── README.md                             # Bilingual EN/VI user & SEO guide
└── assets/icon.svg
```

## License / Giấy phép

MIT License - Copyright (c) 2026 Vietnam Enterprise Community Development Co., Ltd. (VBC).
