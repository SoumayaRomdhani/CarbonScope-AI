# CarbonScope AI — Sample Sustainability Intelligence Report

## Executive summary
Total estimated emissions are 12,014,972 kg CO2e. The largest hotspot is purchased_goods at 4,811,043 kg CO2e. The top supplier hotspot is MetalParts Global with 1,231,117 kg CO2e. Use the anomaly center to review unusual months and the forecast page to test reduction scenarios.

## Scope split
| scope   |     co2e_kg |
|:--------|------------:|
| Scope 3 | 6.19073e+06 |
| Scope 2 | 3.78161e+06 |
| Scope 1 | 2.04263e+06 |

## Top hotspots
| category              | supplier_name       |    total_co2e_kg |   total_spend_usd |
|:----------------------|:--------------------|-----------------:|------------------:|
| purchased_goods       | MetalParts Global   |      1.23112e+06 |       2.36265e+06 |
| purchased_goods       | ProcureX Materials  |      1.15229e+06 |       2.14654e+06 |
| purchased_goods       | OfficeCore Supplies |      1.12114e+06 |       2.08436e+06 |
| purchased_electricity | Tunis Power Utility | 907590           |  424403           |
| purchased_electricity | North Africa Power  | 890537           |  424287           |

## Top anomalies
| month   | supplier_name       | category              | scope   |   total_co2e_kg |   total_spend_usd |   txn_count |   prev_co2e_kg |   change_ratio |   month_num |   anomaly_score | is_anomaly   |
|:--------|:--------------------|:----------------------|:--------|----------------:|------------------:|------------:|---------------:|---------------:|------------:|----------------:|:-------------|
| 2024-01 | MetalParts Global   | purchased_goods       | Scope 3 |         76831   |          155979   |          25 |        1554.53 |        49.4238 |           1 |       -0.190159 | True         |
| 2025-01 | ProcureX Materials  | purchased_goods       | Scope 3 |         78279.1 |          145029   |          28 |       60368.1  |         1.2967 |           1 |       -0.163039 | True         |
| 2024-01 | North Africa Power  | purchased_electricity | Scope 2 |         70312.6 |           33721   |          22 |        1554.53 |        45.2306 |           1 |       -0.1592   | True         |
| 2024-01 | OfficeCore Supplies | purchased_goods       | Scope 3 |         48431.9 |           89303.4 |          19 |        1554.53 |        31.1553 |           1 |       -0.150849 | True         |
| 2024-01 | ProcureX Materials  | purchased_goods       | Scope 3 |         46881.1 |           83443.7 |          18 |        1554.53 |        30.1576 |           1 |       -0.147803 | True         |

## Forecast
| month   | category              | scope   |   forecast_co2e_kg |
|:--------|:----------------------|:--------|-------------------:|
| 2026-01 | business_travel       | Scope 3 |           15071.2  |
| 2026-02 | business_travel       | Scope 3 |           15382.3  |
| 2026-01 | cloud_services        | Scope 3 |            3979.66 |
| 2026-02 | cloud_services        | Scope 3 |            4055.1  |
| 2026-01 | employee_commuting    | Scope 3 |             994.79 |
| 2026-02 | employee_commuting    | Scope 3 |            1244.49 |
| 2026-01 | mobile_combustion     | Scope 1 |           15456.3  |
| 2026-02 | mobile_combustion     | Scope 1 |           15142.1  |
| 2026-01 | packaging             | Scope 3 |           22778.4  |
| 2026-02 | packaging             | Scope 3 |           26490.6  |
| 2026-01 | purchased_electricity | Scope 2 |          149807    |
| 2026-02 | purchased_electricity | Scope 2 |          148469    |
| 2026-01 | purchased_goods       | Scope 3 |          198499    |
| 2026-02 | purchased_goods       | Scope 3 |          210952    |
| 2026-01 | refrigerants          | Scope 1 |           57162.6  |
| 2026-02 | refrigerants          | Scope 1 |           34982.6  |
| 2026-01 | stationary_combustion | Scope 1 |           28853.8  |
| 2026-02 | stationary_combustion | Scope 1 |           26850.4  |
| 2026-01 | upstream_transport    | Scope 3 |            3018.37 |
| 2026-02 | upstream_transport    | Scope 3 |            3087.49 |
| 2026-01 | waste                 | Scope 3 |            6345.45 |
| 2026-02 | waste                 | Scope 3 |            6675    |
