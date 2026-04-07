from pathlib import Path
import sys

ROOT_DIR = Path(__file__).resolve().parents[1]
if str(ROOT_DIR) not in sys.path:
    sys.path.append(str(ROOT_DIR))

import json
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

from src.config import MODELS_DIR, RAW_DATA_DIR
from src.inference import (
    estimate_from_payload,
    forecast_next_months,
    generate_summary,
    get_anomalies,
    get_hotspots,
    get_overview,
    load_monthly_emissions,
    load_transactions,
    predict_category,
)

st.set_page_config(page_title='CarbonScope AI', page_icon='🌿', layout='wide')

st.markdown(
    '''
    <style>
    .block-container {padding-top: 1.5rem; padding-bottom: 2rem;}
    .main-title {font-size: 2.2rem; font-weight: 700; margin-bottom: 0.1rem;}
    .subtitle {color: #4f5d75; margin-bottom: 1.2rem;}
    .metric-card {
        background: linear-gradient(135deg, rgba(33,150,83,0.08), rgba(56,142,60,0.02));
        border: 1px solid rgba(46,125,50,0.15);
        border-radius: 16px;
        padding: 1rem 1.2rem;
        box-shadow: 0 6px 20px rgba(0,0,0,0.04);
    }
    </style>
    ''',
    unsafe_allow_html=True,
)

transactions = load_transactions()
monthly = load_monthly_emissions()
overview = get_overview()
metrics_path = MODELS_DIR / 'metrics.json'
metrics = json.loads(metrics_path.read_text(encoding='utf-8')) if metrics_path.exists() else {}

st.markdown('<div class="main-title">CarbonScope AI</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="subtitle">AI-powered carbon intelligence for Scope 1, 2 and 3 estimation, anomaly detection and forecasting.</div>',
    unsafe_allow_html=True,
)

summary_col, score_col = st.columns([3, 1])
with summary_col:
    st.info(generate_summary())
with score_col:
    st.metric('Classifier F1', metrics.get('classifier', {}).get('macro_f1', 'n/a'))

col1, col2, col3, col4 = st.columns(4)
with col1:
    st.metric('Transactions', f"{len(transactions):,}")
with col2:
    st.metric('Total CO2e (kg)', f"{overview['total_co2e_kg']:,.0f}")
with col3:
    st.metric('Suppliers', f"{transactions['supplier_name'].nunique():,}")
with col4:
    st.metric('Forecast RMSE', metrics.get('forecast', {}).get('rmse', 'n/a'))

tab1, tab2, tab3, tab4, tab5 = st.tabs([
    'Overview', 'Hotspots', 'Anomalies', 'Forecast', 'AI Workbench'
])

with tab1:
    scope_df = pd.DataFrame(overview['by_scope'])
    cat_df = pd.DataFrame(overview['top_categories'])
    c1, c2 = st.columns(2)
    with c1:
        fig = px.pie(scope_df, names='scope', values='co2e_kg', title='Emissions split by scope')
        st.plotly_chart(fig, use_container_width=True)
    with c2:
        fig = px.bar(cat_df, x='category', y='co2e_kg', title='Top carbon categories')
        st.plotly_chart(fig, use_container_width=True)

    st.subheader('Recent transactions')
    st.dataframe(transactions.sort_values('date', ascending=False).head(20), use_container_width=True)

with tab2:
    hotspots_df = pd.DataFrame(get_hotspots())
    fig = px.treemap(hotspots_df, path=['category', 'supplier_name'], values='total_co2e_kg', title='Supplier hotspot treemap')
    st.plotly_chart(fig, use_container_width=True)
    st.dataframe(hotspots_df, use_container_width=True)

with tab3:
    anomalies_df = pd.DataFrame(get_anomalies())
    if not anomalies_df.empty:
        fig = px.scatter(
            anomalies_df,
            x='total_spend_usd',
            y='total_co2e_kg',
            color='category',
            hover_data=['supplier_name', 'month'],
            title='Detected anomaly candidates',
        )
        st.plotly_chart(fig, use_container_width=True)
        st.dataframe(anomalies_df, use_container_width=True)
    else:
        st.success('No anomalies detected in the current dataset.')

with tab4:
    forecast_df = pd.DataFrame(forecast_next_months(3))
    fig = px.line(forecast_df, x='month', y='forecast_co2e_kg', color='category', markers=True, title='Next 3 months forecast by category')
    st.plotly_chart(fig, use_container_width=True)
    st.dataframe(forecast_df, use_container_width=True)

with tab5:
    st.subheader('Classify a new transaction')
    c1, c2 = st.columns(2)
    with c1:
        supplier_name = st.text_input('Supplier name', value='BlueRoute Logistics')
        description = st.text_area('Description', value='inbound freight shipment from port to warehouse')
        department = st.selectbox('Department', options=sorted(transactions['department'].unique()))
    with c2:
        country = st.selectbox('Country', options=sorted(transactions['country'].unique()))
        unit = st.selectbox('Unit', options=sorted(transactions['unit'].unique()))
        amount_usd = st.number_input('Amount (USD)', min_value=0.0, value=1500.0, step=50.0)

    if st.button('Predict category'):
        prediction = predict_category(
            {
                'supplier_name': supplier_name,
                'description': description,
                'department': department,
                'country': country,
                'unit': unit,
                'amount_usd': amount_usd,
            }
        )
        st.json(prediction)

    st.subheader('Estimate emissions')
    category = st.selectbox('Category for emissions estimate', options=sorted(transactions['category'].unique()))
    quantity = st.number_input('Quantity', min_value=0.0, value=100.0, step=10.0)
    if st.button('Estimate CO2e'):
        estimate = estimate_from_payload(
            {
                'category': category,
                'quantity': quantity,
                'supplier_name': supplier_name,
                'description': description,
            }
        )
        st.json(estimate)

st.caption(f'Data path: {RAW_DATA_DIR} | Models path: {MODELS_DIR}')
