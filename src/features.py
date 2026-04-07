from __future__ import annotations

import pandas as pd


def build_text_feature(df: pd.DataFrame) -> pd.Series:
    cols = ['supplier_name', 'description', 'department', 'country', 'unit']
    safe = df[cols].fillna('')
    return safe.apply(lambda row: ' | '.join(str(v) for v in row.values if str(v).strip()), axis=1)


def add_time_features(df: pd.DataFrame, date_col: str = 'month') -> pd.DataFrame:
    out = df.copy()
    month_index = pd.to_datetime(out[date_col] + '-01')
    out['year'] = month_index.dt.year
    out['month_num'] = month_index.dt.month
    out['quarter'] = month_index.dt.quarter
    return out
