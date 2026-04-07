from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from typing import Any

import joblib
import pandas as pd

from src.config import MODELS_DIR, RAW_DATA_DIR
from src.emissions import estimate_emissions
from src.features import build_text_feature


@lru_cache(maxsize=1)
def load_transactions() -> pd.DataFrame:
    return pd.read_csv(RAW_DATA_DIR / 'transactions.csv', parse_dates=['date'])


@lru_cache(maxsize=1)
def load_monthly_emissions() -> pd.DataFrame:
    return pd.read_csv(RAW_DATA_DIR / 'monthly_emissions.csv')


@lru_cache(maxsize=1)
def load_classifier(model_dir: Path | None = None):
    model_dir = model_dir or MODELS_DIR
    return joblib.load(model_dir / 'transaction_classifier.joblib')


@lru_cache(maxsize=1)
def load_anomaly_artifact(model_dir: Path | None = None) -> dict[str, Any]:
    model_dir = model_dir or MODELS_DIR
    artifact = joblib.load(model_dir / 'anomaly_model.joblib')
    artifact['scored'] = pd.read_csv(model_dir / 'anomaly_scored.csv')
    return artifact


@lru_cache(maxsize=1)
def load_forecast_artifact(model_dir: Path | None = None) -> dict[str, Any]:
    model_dir = model_dir or MODELS_DIR
    return joblib.load(model_dir / 'forecast_model.joblib')


CATEGORY_TO_SCOPE = {
    'stationary_combustion': 'Scope 1',
    'mobile_combustion': 'Scope 1',
    'refrigerants': 'Scope 1',
    'purchased_electricity': 'Scope 2',
    'business_travel': 'Scope 3',
    'employee_commuting': 'Scope 3',
    'purchased_goods': 'Scope 3',
    'upstream_transport': 'Scope 3',
    'waste': 'Scope 3',
    'cloud_services': 'Scope 3',
    'packaging': 'Scope 3',
}


def predict_category(payload: dict[str, Any]) -> dict[str, Any]:
    model = load_classifier()
    frame = pd.DataFrame([payload])
    if 'amount_usd' not in frame.columns:
        frame['amount_usd'] = 0.0
    if 'unit' not in frame.columns:
        frame['unit'] = ''
    for col in ['supplier_name', 'description', 'department', 'country', 'unit']:
        if col not in frame.columns:
            frame[col] = ''
    frame['text'] = build_text_feature(frame)
    X = frame[['text', 'amount_usd']]
    pred = model.predict(X)[0]
    proba = model.predict_proba(X)[0]
    classes = model.named_steps['clf'].classes_
    top_idx = proba.argmax()
    return {
        'predicted_category': str(pred),
        'predicted_scope': CATEGORY_TO_SCOPE[str(pred)],
        'confidence': round(float(proba[top_idx]), 4),
        'top_candidates': [
            {'category': str(label), 'probability': round(float(prob), 4)}
            for label, prob in sorted(zip(classes, proba), key=lambda x: x[1], reverse=True)[:3]
        ],
    }


def estimate_from_payload(payload: dict[str, Any]) -> dict[str, Any]:
    category = payload.get('category')
    quantity = float(payload.get('quantity', 0.0))
    result = estimate_emissions(
        category=category,
        quantity=quantity,
        description=str(payload.get('description', '')),
        supplier_name=str(payload.get('supplier_name', '')),
    )
    return result.__dict__


def get_overview() -> dict[str, Any]:
    df = load_transactions().copy()
    total = float(df['co2e_kg'].sum())
    by_scope = df.groupby('scope', as_index=False)['co2e_kg'].sum().sort_values('co2e_kg', ascending=False)
    top_categories = df.groupby('category', as_index=False)['co2e_kg'].sum().sort_values('co2e_kg', ascending=False).head(5)
    top_suppliers = df.groupby('supplier_name', as_index=False)['co2e_kg'].sum().sort_values('co2e_kg', ascending=False).head(8)
    return {
        'total_co2e_kg': round(total, 2),
        'by_scope': by_scope.to_dict(orient='records'),
        'top_categories': top_categories.to_dict(orient='records'),
        'top_suppliers': top_suppliers.to_dict(orient='records'),
    }


def get_hotspots(limit: int = 10) -> list[dict[str, Any]]:
    df = load_transactions().copy()
    hotspots = (
        df.groupby(['category', 'supplier_name'], as_index=False)
        .agg(total_co2e_kg=('co2e_kg', 'sum'), total_spend_usd=('amount_usd', 'sum'))
        .sort_values('total_co2e_kg', ascending=False)
        .head(limit)
    )
    return hotspots.to_dict(orient='records')


def get_anomalies(limit: int = 15) -> list[dict[str, Any]]:
    scored = load_anomaly_artifact()['scored']
    anomalies = scored[scored['is_anomaly']].sort_values('anomaly_score').head(limit)
    return anomalies.to_dict(orient='records')


def forecast_next_months(periods: int = 3) -> list[dict[str, Any]]:
    artifact = load_forecast_artifact()
    model = artifact['model']
    history = artifact['history'].copy()
    history['month_dt'] = pd.to_datetime(history['month'] + '-01')

    forecasts: list[dict[str, Any]] = []
    for category, category_df in history.groupby('category'):
        cat_hist = category_df.sort_values('month_dt').copy()
        for _ in range(periods):
            next_dt = cat_hist['month_dt'].max() + pd.offsets.MonthBegin(1)
            lag_1 = float(cat_hist['total_co2e_kg'].iloc[-1])
            lag_2 = float(cat_hist['total_co2e_kg'].iloc[-2]) if len(cat_hist) > 1 else lag_1
            rolling_mean_3 = float(cat_hist['total_co2e_kg'].tail(3).mean())
            row = pd.DataFrame([
                {
                    'lag_1': lag_1,
                    'lag_2': lag_2,
                    'rolling_mean_3': rolling_mean_3,
                    'month_num': int(next_dt.month),
                    'quarter': int(next_dt.quarter),
                    'year': int(next_dt.year),
                    'category': category,
                }
            ])
            pred = float(model.predict(row)[0])
            pred = max(pred, 0.0)
            cat_hist = pd.concat(
                [
                    cat_hist,
                    pd.DataFrame(
                        [
                            {
                                'month': next_dt.strftime('%Y-%m'),
                                'scope': CATEGORY_TO_SCOPE[category],
                                'category': category,
                                'total_co2e_kg': pred,
                                'total_spend_usd': 0.0,
                                'txn_count': 0,
                                'month_dt': next_dt,
                            }
                        ]
                    ),
                ],
                ignore_index=True,
            )
            forecasts.append(
                {
                    'month': next_dt.strftime('%Y-%m'),
                    'category': category,
                    'scope': CATEGORY_TO_SCOPE[category],
                    'forecast_co2e_kg': round(pred, 2),
                }
            )
    return forecasts


def generate_summary() -> str:
    overview = get_overview()
    top_category = overview['top_categories'][0]
    top_supplier = overview['top_suppliers'][0]
    return (
        f"Total estimated emissions are {overview['total_co2e_kg']:,.0f} kg CO2e. "
        f"The largest hotspot is {top_category['category']} at {top_category['co2e_kg']:,.0f} kg CO2e. "
        f"The top supplier hotspot is {top_supplier['supplier_name']} with {top_supplier['co2e_kg']:,.0f} kg CO2e. "
        f"Use the anomaly center to review unusual months and the forecast page to test reduction scenarios."
    )
