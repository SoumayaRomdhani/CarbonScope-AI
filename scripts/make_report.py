from pathlib import Path
import sys

ROOT_DIR = Path(__file__).resolve().parents[1]
if str(ROOT_DIR) not in sys.path:
    sys.path.append(str(ROOT_DIR))

from pathlib import Path

import pandas as pd

from src.config import REPORTS_DIR
from src.inference import forecast_next_months, generate_summary, get_anomalies, get_hotspots, get_overview


if __name__ == '__main__':
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    overview = get_overview()
    hotspots = pd.DataFrame(get_hotspots(5))
    anomalies = pd.DataFrame(get_anomalies(5))
    forecast = pd.DataFrame(forecast_next_months(2))

    report = f"""# CarbonScope AI — Sample Sustainability Intelligence Report

## Executive summary
{generate_summary()}

## Scope split
{pd.DataFrame(overview['by_scope']).to_markdown(index=False)}

## Top hotspots
{hotspots.to_markdown(index=False)}

## Top anomalies
{anomalies.to_markdown(index=False) if not anomalies.empty else 'No anomalies detected.'}

## Forecast
{forecast.to_markdown(index=False)}
"""
    out = REPORTS_DIR / 'sample_report.md'
    out.write_text(report, encoding='utf-8')
    print(out)
