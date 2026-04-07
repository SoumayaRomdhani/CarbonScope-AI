# CarbonScope AI

A project for **greentech / ESG / carbon intelligence**.

CarbonScope AI helps a company estimate, explore, and explain carbon emissions from operational data. It includes:
- synthetic but realistic corporate emissions data
- **transaction classification** with NLP + ML
- **carbon estimation** using category-based emissions factors
- **anomaly detection** for unusual supplier/month behavior
- **forecasting** for future emissions by category
- a **FastAPI backend**
- a **Streamlit dashboard**

---

## 1) Project structure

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
├── reports/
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
```

---

## 2) What the app does

### A. Carbon accounting engine
Maps each transaction to a carbon category and estimates **CO2e**.

### B. AI transaction classifier
Predicts the most likely carbon category from:
- supplier name
- description
- department
- country
- amount
- unit

### C. Anomaly center
Flags strange supplier-month combinations based on emissions, spend, transaction count, and change ratio.

### D. Forecasting
Predicts the next 3 months of emissions per category.

### E. Dashboard + API
You can explore everything visually in Streamlit or through API endpoints.

---

## 3) Categories included

- stationary_combustion
- mobile_combustion
- refrigerants
- purchased_electricity
- business_travel
- employee_commuting
- purchased_goods
- upstream_transport
- waste
- cloud_services
- packaging

Scopes:
- **Scope 1**: direct fuel / refrigerants
- **Scope 2**: purchased electricity
- **Scope 3**: travel, suppliers, logistics, cloud, waste, packaging, commuting

---

## 4) How to run

### Step 1 — create environment

```bash
python -m venv .venv
```

Windows:
```bash
.venv\Scripts\activate
```

Mac/Linux:
```bash
source .venv/bin/activate
```

### Step 2 — install dependencies

```bash
pip install -r requirements.txt
```

### Step 3 — generate data

```bash
python scripts/generate_data.py
```

### Step 4 — train models

```bash
python scripts/train_models.py
```

### Step 5 — run the dashboard

```bash
streamlit run app/streamlit_app.py
```

### Step 6 — run the API

```bash
uvicorn api.main:app --reload
```

---

## 5) API endpoints

### Health
```http
GET /health
```

### Overview
```http
GET /overview
```

### Hotspots
```http
GET /hotspots?limit=10
```

### Anomalies
```http
GET /anomalies?limit=15
```

### Forecast
```http
GET /forecast?periods=3
```

### Summary
```http
GET /summary
```

### Classify a new transaction
```http
POST /classify_transaction
Content-Type: application/json

{
  "supplier_name": "BlueRoute Logistics",
  "description": "inbound freight shipment from port to warehouse",
  "department": "Operations",
  "country": "Tunisia",
  "unit": "ton_km",
  "amount_usd": 1500
}
```

### Estimate emissions
```http
POST /estimate_emissions
Content-Type: application/json

{
  "category": "upstream_transport",
  "quantity": 2500,
  "supplier_name": "BlueRoute Logistics",
  "description": "inbound freight shipment"
}
```

---

## 6) Suggested portfolio pitch

**CarbonScope AI** is an AI-powered ESG analytics platform that estimates Scope 1, 2, and 3 emissions from operational data, classifies transactions into carbon categories, detects anomalies, and forecasts future emissions through an interactive dashboard and API.

Tech stack:
- Python
- pandas / NumPy
- scikit-learn
- FastAPI
- Streamlit
- Plotly

---

## 7) Next upgrades you can add

- supplier-level benchmark scoring
- LLM-generated sustainability narrative
- scenario simulator for reduction strategies
- document parsing from invoices / ESG PDFs
- geospatial logistics map
- model monitoring and drift checks

---

## 8) Quick demo flow

1. Generate synthetic data.
2. Train the ML models.
3. Open the dashboard.
4. Classify a new transaction.
5. Estimate emissions.
6. Inspect anomalies.
7. Show the forecast page.
8. Export the sample markdown report.

---

## 9) Create a report

```bash
python scripts/make_report.py
```

This creates:

```text
reports/sample_report.md
```

---

## 10) Notes

This project uses **synthetic corporate data** for demonstration, so it is safe to publish on GitHub and easy to extend with real data later.
