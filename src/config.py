from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT_DIR / 'data'
RAW_DATA_DIR = DATA_DIR / 'raw'
PROCESSED_DATA_DIR = DATA_DIR / 'processed'
EXTERNAL_DATA_DIR = DATA_DIR / 'external'
MODELS_DIR = ROOT_DIR / 'models'
REPORTS_DIR = ROOT_DIR / 'reports'
RANDOM_STATE = 42

DEFAULT_FACTORS = {
    'stationary_combustion': {'scope': 'Scope 1', 'unit': 'liter', 'factor_kg_per_unit': 2.68},
    'mobile_combustion': {'scope': 'Scope 1', 'unit': 'liter', 'factor_kg_per_unit': 2.31},
    'refrigerants': {'scope': 'Scope 1', 'unit': 'kg', 'factor_kg_per_unit': 1430.0},
    'purchased_electricity': {'scope': 'Scope 2', 'unit': 'kwh', 'factor_kg_per_unit': 0.42},
    'business_travel': {'scope': 'Scope 3', 'unit': 'km', 'factor_kg_per_unit': 0.16},
    'employee_commuting': {'scope': 'Scope 3', 'unit': 'km', 'factor_kg_per_unit': 0.11},
    'purchased_goods': {'scope': 'Scope 3', 'unit': 'usd', 'factor_kg_per_unit': 0.55},
    'upstream_transport': {'scope': 'Scope 3', 'unit': 'ton_km', 'factor_kg_per_unit': 0.09},
    'waste': {'scope': 'Scope 3', 'unit': 'kg', 'factor_kg_per_unit': 0.58},
    'cloud_services': {'scope': 'Scope 3', 'unit': 'usd', 'factor_kg_per_unit': 0.08},
    'packaging': {'scope': 'Scope 3', 'unit': 'kg', 'factor_kg_per_unit': 1.90},
}
