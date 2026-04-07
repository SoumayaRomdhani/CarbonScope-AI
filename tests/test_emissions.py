from pathlib import Path
import sys

ROOT_DIR = Path(__file__).resolve().parents[1]
if str(ROOT_DIR) not in sys.path:
    sys.path.append(str(ROOT_DIR))

from src.emissions import estimate_emissions


def test_estimate_emissions_positive():
    result = estimate_emissions('purchased_electricity', 100)
    assert result.co2e_kg == 42.0
    assert result.scope == 'Scope 2'
