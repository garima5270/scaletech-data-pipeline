# src/load/snowflake_load.py
import json
import pandas as pd
import snowflake.connector
from pandas.api.types import is_scalar
from ..config import Settings

TS_COLS = {
    "TECH_DAILY_GITHUB": {"LATEST_RELEASE_AT", "PULLED_AT", "PUSHED_AT", "CREATED_AT", "UPDATED_AT"},
    "TECH_DAILY_PYPI":   {"LATEST_RELEASE_AT", "PULLED_AT"},
}
DATE_COLS = {
    "TECH_DAILY_GITHUB": {"AS_OF_DATE"},
    "TECH_DAILY_PYPI":   {"AS_OF_DATE"},
}
JSON_COLS = {
    "TECH_DAILY_GITHUB": {"TOPICS", "RAW_JSON"},
    "TECH_DAILY_PYPI":   {"RAW_JSON"},
}

def get_conn():
    return snowflake.connector.connect(
        account=Settings.SNOWFLAKE_ACCOUNT,
        user=Settings.SNOWFLAKE_USER,
        password=Settings.SNOWFLAKE_PASSWORD,
        warehouse=Settings.SNOWFLAKE_WAREHOUSE,
        database=Settings.SNOWFLAKE_DATABASE,
        schema=Settings.SNOWFLAKE_SCHEMA,
        role=Settings.SNOWFLAKE_ROLE,
    )

def _to_iso_ts(x):
    if x is None or pd.isna(x):
        return None
    try:
        return pd.to_datetime(x, utc=True).isoformat()
    except Exception:
        return None

def _to_date_str(x):
    if x is None or pd.isna(x):
        return None
    try:
        ts = pd.to_datetime(x)
        return ts.date().isoformat()
    except Exception:
        return None

def _is_missing(v) -> bool:
    if v is None or v is pd.NaT:
        return True
    if is_scalar(v):
        try:
            return pd.isna(v)
        except Exception:
            return False
    return False

def _prep_rows(table: str, df: pd.DataFrame):
    cols = list(df.columns)
    ts_cols   = TS_COLS.get(table, set())
    date_cols = DATE_COLS.get(table, set())
    json_cols = JSON_COLS.get(table, set())

    select_exprs = []
    for c in cols:
        if c in json_cols:
            select_exprs.append("PARSE_JSON(%s)")
        elif c in ts_cols:
            select_exprs.append("TO_TIMESTAMP_TZ(%s)")
        elif c in date_cols:
            select_exprs.append("TO_DATE(%s)")
        else:
            select_exprs.append("%s")

    rows = []
    for tup in df.itertuples(index=False, name=None):
        out = []
        for c, v in zip(cols, tup):
            if c in json_cols:
                out.append(None if _is_missing(v) else json.dumps(v))
            elif c in ts_cols:
                out.append(None if _is_missing(v) else _to_iso_ts(v))
            elif c in date_cols:
                out.append(None if _is_missing(v) else _to_date_str(v))
            else:
                out.append(None if _is_missing(v) else v)
        rows.append(tuple(out))

    return cols, select_exprs, rows

def write_df(table: str, df: pd.DataFrame) -> int:
    if df.empty:
        return 0

    cols, exprs, rows = _prep_rows(table, df)
    if not {"AS_OF_DATE", "CANONICAL_NAME"}.issubset(cols):
        raise ValueError("MERGE key requires AS_OF_DATE and CANONICAL_NAME")

    sel = ", ".join(f"{e} AS {c}" for c, e in zip(cols, exprs))
    non_keys = [c for c in cols if c not in ("AS_OF_DATE", "CANONICAL_NAME")]

    sql = f"""
MERGE INTO {table} t
USING (SELECT {sel}) s
ON t.AS_OF_DATE = s.AS_OF_DATE AND t.CANONICAL_NAME = s.CANONICAL_NAME
WHEN MATCHED THEN UPDATE SET {", ".join(f"t.{c} = s.{c}" for c in non_keys)}
WHEN NOT MATCHED THEN INSERT ({", ".join(cols)}) VALUES ({", ".join(f"s.{c}" for c in cols)})
"""

    with get_conn() as conn, conn.cursor() as cur:
        for r in rows:
            cur.execute(sql, r)
    return len(rows)