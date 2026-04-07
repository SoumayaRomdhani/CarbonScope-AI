# CarbonScope AI

**AI-powered carbon intelligence platform for ESG analytics**  
CarbonScope AI estimates corporate emissions from operational data, classifies transactions into carbon categories, detects unusual emission patterns, and forecasts future emissions through an interactive dashboard and API.

> A portfolio project designed to demonstrate end-to-end applied machine learning in a high-impact business domain: **greentech, ESG, and carbon analytics**.

---

## Why this project matters

Measuring emissions is no longer just a reporting exercise. Companies increasingly need to understand **where emissions come from, which suppliers or activities drive them, and how those patterns change over time**.

CarbonScope AI addresses that problem by combining:

- **business logic** for carbon estimation
- **machine learning** for transaction classification
- **anomaly detection** for emission risk monitoring
- **forecasting** for forward-looking analysis
- **product thinking** through a dashboard and REST API

This makes the project much closer to a real analytics product than a standalone notebook.

---

## What the project does

CarbonScope AI takes company-style operational data such as supplier transactions, travel activity, logistics, electricity usage, and service records, then:

- classifies each transaction into a carbon category
- maps emissions across **Scope 1, Scope 2, and Scope 3**
- estimates **CO2e** using category-based emission factors
- identifies unusual supplier/month patterns
- forecasts future emissions by category
- exposes results through:
  - a **Streamlit dashboard**
  - a **FastAPI backend**

---

## Key features

### 1. Carbon estimation engine
Maps business activities to carbon categories and estimates emissions in **kg CO2e**.

### 2. AI transaction classification
Predicts the most likely carbon category from transaction attributes such as:

- supplier name
- description
- department
- country
- amount
- unit

### 3. Anomaly detection
Flags unusual supplier-month combinations based on patterns in:

- total spend
- total emissions
- transaction count
- month-over-month change

### 4. Forecasting
Predicts future emissions by category to support planning and monitoring.

### 5. Dashboard + API
Makes results accessible through both a visual analytics interface and reusable endpoints.

---

## Carbon categories included

- `stationary_combustion`
- `mobile_combustion`
- `refrigerants`
- `purchased_electricity`
- `business_travel`
- `employee_commuting`
- `purchased_goods`
- `upstream_transport`
- `waste`
- `cloud_services`
- `packaging`

### Scope mapping
- **Scope 1**: direct emissions such as fuel combustion and refrigerants
- **Scope 2**: purchased electricity
- **Scope 3**: suppliers, travel, logistics, waste, cloud services, packaging, commuting

---

## Project architecture

```text
carbonscope_ai/
├── api/
│   └── main.py
├── app/
│   └── streamlit_app.py
├── data/
│   ├── external/
│   ├── processed/
│   └── raw/
├── models/
│   ├── anomaly_model.joblib
│   ├── forecast_model.joblib
│   ├── transaction_classifier.joblib
│   └── metrics.json
├── reports/
│   └── sample_report.md
├── scripts/
│   ├── generate_data.py
│   ├── make_report.py
│   └── train_models.py
├── src/
│   ├── config.py
│   ├── data_generation.py
│   ├── emissions.py
│   ├── features.py
│   ├── inference.py
│   └── training.py
├── tests/
│   └── test_emissions.py
├── requirements.txt
└── README.md
