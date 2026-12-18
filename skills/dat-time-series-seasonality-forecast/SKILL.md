---
name: dat-time-series-seasonality-forecast
description: >-
  Use when: Forecasting weekly or monthly revenue, order volume, support tickets, or inventory demand. Decomposes business time series into trend, seasonal, and residual components, evaluates stationarity, and builds interpretable baseline forecasts with backtested prediction intervals. Produces: Cleaned, gap-free time series with documented outlier/event annotations. | Kích hoạt khi cần: Phân rã chuỗi thời gian, tính mùa vụ và dự báo cơ sở - Phân rã chuỗi thời gian kinh doanh thành xu hướng, mùa vụ và phần dư, kiểm tra tính dừng và xây dựng mô hình dự báo cơ sở dễ giải thích kèm khoảng tin cậy đã backtest..
---

# Time-Series Decomposition, Seasonality, and Baseline Forecasting (Phân rã chuỗi thời gian, tính mùa vụ và dự báo cơ sở)

> **Language Rule / Quy tắc ngôn ngữ:** Respond in the user's language (English or Vietnamese) or bilingually when requested.
> **Category / Danh mục:** Data Analytics & Spreadsheets | **Repository:** `vbc-official/dat-time-series-seasonality-forecast`
> **VI Summary:** Phân rã chuỗi thời gian kinh doanh thành xu hướng, mùa vụ và phần dư, kiểm tra tính dừng và xây dựng mô hình dự báo cơ sở dễ giải thích kèm khoảng tin cậy đã backtest.

## 1. When to Use / Khi nào kích hoạt
- Forecasting weekly or monthly revenue, order volume, support tickets, or inventory demand.
- Separating true underlying growth from predictable seasonal peaks (holidays, weekends, end-of-quarter).
- Establishing an honest benchmark (Seasonal Naive, ETS, Prophet/SARIMA) before investing in complex ML.

## 2. Core Principles & Standards / Nguyên tắc & Tiêu chuẩn
- Always evaluate forecasts using rolling-origin (time-series) cross-validation, never random train/test splits.
- Benchmark every model against a simple Seasonal Naive baseline; if a complex model cannot beat it, do not ship it.
- Report point forecasts alongside prediction intervals (e.g., 80% and 95% bands) and error metrics (MAPE/sMAPE/MAE/RMSE).

## 3. Required Inputs / Dữ liệu đầu vào
| Input Field | Requirement & Format |
| :--- | :--- |
| **Time-Series Table** | Regularly spaced date/timestamp column and numeric target metric. |
| **Forecast Horizon** | Number of future periods to predict (e.g., next 12 weeks or 6 months). |
| **Known Calendar Events** | Holidays, major promotions, price changes, or outage dates. |
| **Evaluation Metric** | Preferred error metric (MAE, RMSE, sMAPE, or WAPE for intermittent/zero-heavy series). |

## 4. Step-by-Step Workflow / Quy trình thực hiện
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

## 5. Rules, Formulas & Guardrails / Quy tắc kiểm soát
- WAPE (Weighted Absolute Percentage Error) = SUM(|y_t - y_hat_t|) / SUM(|y_t|); preferred over MAPE when values near zero exist.
- Multiplicative Decomposition: Y_t = Trend_t * Seasonal_t * Residual_t (use when seasonal swing grows with trend).
- Forecast Bias = MEAN(y_hat_t - y_t); persistent non-zero bias requires model recalibration.

## 6. Common Pitfalls & Verification Checklist / Lỗi thường gặp & Checklist nghiệm thu
### Common Pitfalls to Avoid
- [!] Using random k-fold cross-validation on time series, leaking future data into training.
- [!] Computing MAPE on series containing zeros, producing division-by-zero or infinite errors.
- [!] Comparing month-over-month totals without adjusting for 28-day vs 31-day months or number of weekends.

### Verification Checklist
- [ ] Cleaned, gap-free time series with documented outlier/event annotations.
- [ ] STL decomposition summary (trend direction, seasonal peak/trough periods, residual diagnostics).
- [ ] Rolling-origin backtest table comparing Seasonal Naive vs candidate models (WAPE, MAE, Bias).
- [ ] Forecast table with point estimates and 80%/95% prediction intervals.
