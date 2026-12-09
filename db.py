import re
import streamlit as st
import pandas as pd
from databricks import sql

IDENTIFIER = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")

def _settings():
    cfg = st.secrets
    return {
        "server_hostname": cfg["server_hostname"].replace("https://", "").rstrip("/"),
        "http_path": cfg["http_path"],
        "access_token": cfg["access_token"],
        "catalog": cfg["catalog"],
        "schema": cfg["schema"],
        "tables": cfg.get("tables", {}),
    }

def get_connection():
    cfg = _settings()
    return sql.connect(
        server_hostname=cfg["server_hostname"],
        http_path=cfg["http_path"],
        access_token=cfg["access_token"],
    )

def _safe_identifier(value):
    value = str(value)
    if not IDENTIFIER.fullmatch(value):
        raise ValueError(f"Invalid SQL identifier: {value!r}")
    return value

@st.cache_data(ttl=60, show_spinner=False)
def load_table(logical_name, limit=500):
    cfg = _settings()
    table = cfg["tables"].get(logical_name)
    if not table:
        return pd.DataFrame()

    catalog = _safe_identifier(cfg["catalog"])
    schema = _safe_identifier(cfg["schema"])
    table = _safe_identifier(table)
    limit = max(1, min(int(limit), 2000))
    query = f"SELECT * FROM `{catalog}`.`{schema}`.`{table}` LIMIT {limit}"

    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute(query)
            rows = cursor.fetchall()
            columns = [d[0] for d in cursor.description] if cursor.description else []
    return pd.DataFrame(rows, columns=columns)

def connection_status():
    try:
        with get_connection() as connection:
            with connection.cursor() as cursor:
                cursor.execute("SELECT 1 AS connection_test")
                result = cursor.fetchone()
        return True, f"Connected successfully. Test query returned: {result[0]}"
    except Exception as exc:
        return False, f"Connection failed: {exc}"
