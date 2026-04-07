from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import joblib
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import IsolationForest, RandomForestRegressor
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import SGDClassifier
from sklearn.metrics import f1_score, mean_absolute_error, mean_squared_error
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from src.config import MODELS_DIR, RAW_DATA_DIR, RANDOM_STATE
from src.features import add_time_features, build_text_feature


def load_transactions(data_dir: Path | None = None) -> pd.DataFrame:
    data_dir = data_dir or RAW_DATA_DIR
    return pd.read_csv(data_dir / 'transactions.csv', parse_dates=['date'])


def load_monthly_emissions(data_dir: Path | None = None) -> pd.DataFrame:
    data_dir = data_dir or RAW_DATA_DIR
    return pd.read_csv(data_dir / 'monthly_emissions.csv')


def train_transaction_classifier(transactions: pd.DataFrame) -> tuple[Pipeline, dict[str, Any]]:
    work = transactions.copy()
    work['text'] = build_text_feature(work)
    X = work[['text', 'amount_usd']]
    y = work['category']

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=RANDOM_STATE, stratify=y
    )

    preprocessor = ColumnTransformer(
        transformers=[
            ('text', TfidfVectorizer(ngram_range=(1, 2), min_df=3, max_features=1200), 'text'),
            ('num', StandardScaler(), ['amount_usd']),
        ]
    )
    model = Pipeline(
        steps=[
            ('prep', preprocessor),
            ('clf', SGDClassifier(loss='log_loss', max_iter=1000, tol=1e-3, random_state=RANDOM_STATE)),
        ]
    )
    model.fit(X_train, y_train)
    pred = model.predict(X_test)
    proba = model.predict_proba(X_test)
    confidence = proba.max(axis=1)
    metrics = {
        'macro_f1': round(f1_score(y_test, pred, average='macro'), 4),
        'weighted_f1': round(f1_score(y_test, pred, average='weighted'), 4),
        'avg_confidence': round(float(confidence.mean()), 4),
    }
    return model, metrics


def _build_anomaly_frame(transactions: pd.DataFrame) -> pd.DataFrame:
    monthly_supplier = (
        transactions.assign(month=lambda df: df['date'].dt.to_period('M').astype(str))
        .groupby(['month', 'supplier_name', 'category', 'scope'], as_index=False)
        .agg(total_co2e_kg=('co2e_kg', 'sum'), total_spend_usd=('amount_usd', 'sum'), txn_count=('transaction_id', 'count'))
        .sort_values(['supplier_name', 'category', 'month'])
    )
    monthly_supplier['prev_co2e_kg'] = monthly_supplier.groupby(['supplier_name', 'category'])['total_co2e_kg'].shift(1)
    monthly_supplier['prev_co2e_kg'] = monthly_supplier['prev_co2e_kg'].fillna(monthly_supplier['total_co2e_kg'].median())
    monthly_supplier['change_ratio'] = monthly_supplier['total_co2e_kg'] / monthly_supplier['prev_co2e_kg'].replace(0, np.nan)
    monthly_supplier['change_ratio'] = monthly_supplier['change_ratio'].replace([np.inf, -np.inf], np.nan).fillna(1.0)
    monthly_supplier['month_num'] = pd.to_datetime(monthly_supplier['month'] + '-01').dt.month
    return monthly_supplier


def train_anomaly_model(transactions: pd.DataFrame) -> tuple[dict[str, Any], pd.DataFrame]:
    frame = _build_anomaly_frame(transactions)
    feature_cols = ['total_co2e_kg', 'total_spend_usd', 'txn_count', 'prev_co2e_kg', 'change_ratio', 'month_num']
    model = IsolationForest(random_state=RANDOM_STATE, contamination=0.06)
    model.fit(frame[feature_cols])
    frame['anomaly_score'] = model.decision_function(frame[feature_cols])
    frame['is_anomaly'] = model.predict(frame[feature_cols]) == -1
    artifact = {'model': model, 'feature_cols': feature_cols}
    return artifact, frame


def _build_forecast_frame(monthly_emissions: pd.DataFrame) -> pd.DataFrame:
    work = add_time_features(monthly_emissions, date_col='month')
    work = work.sort_values(['category', 'month']).copy()
    work['lag_1'] = work.groupby('category')['total_co2e_kg'].shift(1)
    work['lag_2'] = work.groupby('category')['total_co2e_kg'].shift(2)
    work['rolling_mean_3'] = (
        work.groupby('category')['total_co2e_kg']
        .transform(lambda s: s.shift(1).rolling(3, min_periods=1).mean())
    )
    work = work.dropna().reset_index(drop=True)
    return work


def train_forecast_model(monthly_emissions: pd.DataFrame) -> tuple[dict[str, Any], dict[str, float]]:
    frame = _build_forecast_frame(monthly_emissions)
    feature_cols = ['lag_1', 'lag_2', 'rolling_mean_3', 'month_num', 'quarter', 'year', 'category']
    X = frame[feature_cols]
    y = frame['total_co2e_kg']

    split = int(len(frame) * 0.8)
    X_train, X_test = X.iloc[:split], X.iloc[split:]
    y_train, y_test = y.iloc[:split], y.iloc[split:]

    preprocessor = ColumnTransformer(
        transformers=[
            ('cat', OneHotEncoder(handle_unknown='ignore'), ['category']),
            ('num', 'passthrough', ['lag_1', 'lag_2', 'rolling_mean_3', 'month_num', 'quarter', 'year']),
        ]
    )
    model = Pipeline(
        steps=[
            ('prep', preprocessor),
            ('reg', RandomForestRegressor(n_estimators=250, random_state=RANDOM_STATE)),
        ]
    )
    model.fit(X_train, y_train)
    pred = model.predict(X_test)
    metrics = {
        'mae': round(mean_absolute_error(y_test, pred), 3),
        'rmse': round(float(np.sqrt(mean_squared_error(y_test, pred))), 3),
    }
    artifact = {'model': model, 'feature_cols': feature_cols, 'history': monthly_emissions.sort_values(['category', 'month'])}
    return artifact, metrics


def save_training_artifacts(output_dir: Path | None = None) -> dict[str, dict[str, Any]]:
    output_dir = output_dir or MODELS_DIR
    output_dir.mkdir(parents=True, exist_ok=True)

    transactions = load_transactions()
    monthly = load_monthly_emissions()

    classifier, classifier_metrics = train_transaction_classifier(transactions)
    anomaly_artifact, anomaly_scored = train_anomaly_model(transactions)
    forecast_artifact, forecast_metrics = train_forecast_model(monthly)

    joblib.dump(classifier, output_dir / 'transaction_classifier.joblib')
    joblib.dump(anomaly_artifact, output_dir / 'anomaly_model.joblib')
    joblib.dump(forecast_artifact, output_dir / 'forecast_model.joblib')
    anomaly_scored.to_csv(output_dir / 'anomaly_scored.csv', index=False)

    metrics = {
        'classifier': classifier_metrics,
        'forecast': forecast_metrics,
        'anomaly': {
            'anomaly_rate': round(float(anomaly_scored['is_anomaly'].mean()), 4),
            'rows_scored': int(len(anomaly_scored)),
        },
    }
    with open(output_dir / 'metrics.json', 'w', encoding='utf-8') as f:
        json.dump(metrics, f, indent=2)
    return metrics
