from __future__ import annotations

from dataclasses import dataclass
from typing import Dict

from src.config import DEFAULT_FACTORS


@dataclass(frozen=True)
class EmissionEstimate:
    category: str
    scope: str
    unit: str
    factor_kg_per_unit: float
    quantity: float
    co2e_kg: float
    confidence: str


def factor_lookup(category: str) -> Dict[str, float | str]:
    if category not in DEFAULT_FACTORS:
        raise KeyError(f'Unknown category: {category}')
    return DEFAULT_FACTORS[category]


def confidence_from_completeness(description: str, supplier_name: str, quantity: float | None) -> str:
    score = 0
    if description and len(description.strip()) > 8:
        score += 1
    if supplier_name and len(supplier_name.strip()) > 3:
        score += 1
    if quantity is not None and quantity > 0:
        score += 1
    return {3: 'High', 2: 'Medium'}.get(score, 'Low')


def estimate_emissions(category: str, quantity: float, description: str = '', supplier_name: str = '') -> EmissionEstimate:
    factor = factor_lookup(category)
    co2e = round(quantity * float(factor['factor_kg_per_unit']), 3)
    return EmissionEstimate(
        category=category,
        scope=str(factor['scope']),
        unit=str(factor['unit']),
        factor_kg_per_unit=float(factor['factor_kg_per_unit']),
        quantity=quantity,
        co2e_kg=co2e,
        confidence=confidence_from_completeness(description, supplier_name, quantity),
    )
