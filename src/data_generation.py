from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List

import numpy as np
import pandas as pd

from src.config import DEFAULT_FACTORS, RAW_DATA_DIR, RANDOM_STATE
from src.emissions import estimate_emissions


@dataclass(frozen=True)
class Supplier:
    supplier_name: str
    category: str
    country: str
    description_hint: str


CATEGORY_TEMPLATES: Dict[str, List[str]] = {
    'stationary_combustion': [
        'diesel for backup generator',
        'fuel delivery for site generator',
        'boiler fuel refill',
    ],
    'mobile_combustion': [
        'fleet diesel refill',
        'company vehicle fuel card',
        'logistics van fuel',
    ],
    'refrigerants': [
        'cooling gas refill',
        'HVAC refrigerant maintenance',
        'R410A top up',
    ],
    'purchased_electricity': [
        'monthly electricity utility bill',
        'power consumption for head office',
        'electricity invoice',
    ],
    'business_travel': [
        'flight booking for client meeting',
        'hotel and rail trip expense',
        'regional business travel',
    ],
    'employee_commuting': [
        'staff shuttle mileage',
        'employee commuting reimbursement',
        'transport allowance survey estimate',
    ],
    'purchased_goods': [
        'industrial components procurement',
        'office equipment purchase',
        'materials sourcing order',
    ],
    'upstream_transport': [
        'inbound freight shipment',
        'container transport to warehouse',
        'upstream logistics service',
    ],
    'waste': [
        'waste collection service',
        'landfill disposal invoice',
        'recycling and waste treatment',
    ],
    'cloud_services': [
        'cloud hosting invoice',
        'compute usage and data storage',
        'monthly SaaS infrastructure bill',
    ],
    'packaging': [
        'recycled cardboard packaging order',
        'plastic wrap procurement',
        'protective packaging materials',
    ],
}

SUPPLIER_BANK: Dict[str, List[str]] = {
    'stationary_combustion': ['NorthFuel Energy', 'BoilerPro Services', 'Atlas Diesel'],
    'mobile_combustion': ['Shell Fleet', 'DriveGo Mobility', 'Transit Fuel Card'],
    'refrigerants': ['CoolTech HVAC', 'PolarFix Maintenance', 'ClimaGas'],
    'purchased_electricity': ['Tunis Power Utility', 'GreenGrid Electric', 'North Africa Power'],
    'business_travel': ['FlySmart Travel', 'Business Trips Hub', 'Nomad Corporate Travel'],
    'employee_commuting': ['Urban Shuttle Co', 'Mobility Pass', 'EcoMove Staff Transport'],
    'purchased_goods': ['MetalParts Global', 'OfficeCore Supplies', 'ProcureX Materials'],
    'upstream_transport': ['BlueRoute Logistics', 'PortLink Freight', 'CargoBridge'],
    'waste': ['CleanCycle Waste', 'EcoBin Services', 'ReuseWorks'],
    'cloud_services': ['Azure Cloud Services', 'AWS Cloud', 'DataStack Hosting'],
    'packaging': ['PackLoop', 'GreenWrap Industries', 'SmartBox Packaging'],
}

CATEGORY_COUNTRIES = ['Tunisia', 'France', 'Germany', 'Italy', 'Spain', 'Morocco']
DEPARTMENTS = ['Operations', 'Finance', 'Procurement', 'Engineering', 'Sales', 'HR']
NOISE_TOKENS = ['inv', 'svc', 'corp', 'intl', 'co', 'ltd']


def _make_supplier_rows() -> list[Supplier]:
    rows = []
    for category, suppliers in SUPPLIER_BANK.items():
        for name in suppliers:
            rows.append(
                Supplier(
                    supplier_name=name,
                    category=category,
                    country=np.random.choice(CATEGORY_COUNTRIES).item(),
                    description_hint=np.random.choice(CATEGORY_TEMPLATES[category]).item(),
                )
            )
    return rows


def _messy_supplier_name(name: str, rng: np.random.Generator) -> str:
    if rng.random() < 0.18:
        suffix = rng.choice(NOISE_TOKENS).item()
        return f"{name} {suffix}"
    if rng.random() < 0.12:
        return name.replace(' ', '')
    return name


def _sample_quantity(category: str, rng: np.random.Generator) -> float:
    ranges = {
        'stationary_combustion': (80, 1200),
        'mobile_combustion': (40, 600),
        'refrigerants': (0.5, 8.0),
        'purchased_electricity': (800, 12000),
        'business_travel': (150, 4500),
        'employee_commuting': (30, 800),
        'purchased_goods': (500, 9000),
        'upstream_transport': (100, 5000),
        'waste': (20, 900),
        'cloud_services': (200, 4000),
        'packaging': (50, 1500),
    }
    low, high = ranges[category]
    return round(rng.uniform(low, high), 2)


def _sample_amount(quantity: float, category: str, rng: np.random.Generator) -> float:
    multiplier = {
        'stationary_combustion': 1.15,
        'mobile_combustion': 1.35,
        'refrigerants': 28.0,
        'purchased_electricity': 0.19,
        'business_travel': 0.72,
        'employee_commuting': 0.25,
        'purchased_goods': 1.0,
        'upstream_transport': 0.3,
        'waste': 0.18,
        'cloud_services': 1.0,
        'packaging': 0.9,
    }[category]
    jitter = rng.uniform(0.82, 1.25)
    return round(quantity * multiplier * jitter, 2)


def create_synthetic_dataset(n_rows: int = 8000, seed: int = RANDOM_STATE) -> dict[str, pd.DataFrame]:
    rng = np.random.default_rng(seed)
    np.random.seed(seed)
    supplier_rows = _make_supplier_rows()

    suppliers_df = pd.DataFrame([s.__dict__ for s in supplier_rows]).drop_duplicates(subset=['supplier_name'])

    dates = pd.date_range('2024-01-01', '2025-12-31', freq='D')
    records = []
    categories = list(DEFAULT_FACTORS.keys())
    weights = np.array([0.05, 0.06, 0.02, 0.17, 0.11, 0.07, 0.23, 0.09, 0.07, 0.08, 0.05])
    weights = weights / weights.sum()

    for idx in range(n_rows):
        category = rng.choice(categories, p=weights).item()
        supplier = rng.choice(SUPPLIER_BANK[category]).item()
        description = rng.choice(CATEGORY_TEMPLATES[category]).item()
        quantity = _sample_quantity(category, rng)
        amount = _sample_amount(quantity, category, rng)
        estimate = estimate_emissions(category, quantity, description=description, supplier_name=supplier)
        date = rng.choice(dates).item()

        if rng.random() < 0.15:
            description = description.replace('invoice', 'inv').replace('monthly', 'mthly')
        if rng.random() < 0.08:
            description = description.upper()
        if rng.random() < 0.10:
            description = description[: max(10, int(len(description) * 0.65))]
        if rng.random() < 0.06:
            description = ''
        if rng.random() < 0.04:
            quantity = np.nan

        supplier_name = _messy_supplier_name(supplier, rng)

        records.append(
            {
                'transaction_id': f'TXN-{idx+1:06d}',
                'date': pd.Timestamp(date),
                'supplier_name': supplier_name,
                'description': description,
                'department': rng.choice(DEPARTMENTS).item(),
                'country': rng.choice(CATEGORY_COUNTRIES).item(),
                'amount_usd': amount,
                'quantity': quantity,
                'unit': DEFAULT_FACTORS[category]['unit'],
                'category': category,
                'scope': DEFAULT_FACTORS[category]['scope'],
                'emission_factor': DEFAULT_FACTORS[category]['factor_kg_per_unit'],
                'co2e_kg': estimate.co2e_kg if pd.notna(quantity) else np.nan,
                'confidence_label': estimate.confidence if pd.notna(quantity) else 'Low',
            }
        )

    transactions_df = pd.DataFrame(records)
    transactions_df['quantity'] = transactions_df['quantity'].fillna(transactions_df.groupby('category')['quantity'].transform('median'))
    transactions_df['co2e_kg'] = transactions_df['quantity'] * transactions_df['emission_factor']
    transactions_df['month'] = pd.to_datetime(transactions_df['date']).dt.to_period('M').astype(str)

    emission_factors_df = (
        pd.DataFrame.from_dict(DEFAULT_FACTORS, orient='index')
        .reset_index(names='category')
        .sort_values('category')
    )

    monthly_df = (
        transactions_df.groupby(['month', 'scope', 'category'], as_index=False)
        .agg(total_co2e_kg=('co2e_kg', 'sum'), total_spend_usd=('amount_usd', 'sum'), txn_count=('transaction_id', 'count'))
        .sort_values(['month', 'category'])
    )

    return {
        'suppliers': suppliers_df,
        'transactions': transactions_df,
        'emission_factors': emission_factors_df,
        'monthly_emissions': monthly_df,
    }


def save_synthetic_dataset(output_dir: Path | None = None, n_rows: int = 8000, seed: int = RANDOM_STATE) -> dict[str, Path]:
    output_dir = output_dir or RAW_DATA_DIR
    output_dir.mkdir(parents=True, exist_ok=True)
    datasets = create_synthetic_dataset(n_rows=n_rows, seed=seed)
    paths: dict[str, Path] = {}
    for name, df in datasets.items():
        path = output_dir / f'{name}.csv'
        df.to_csv(path, index=False)
        paths[name] = path
    return paths
