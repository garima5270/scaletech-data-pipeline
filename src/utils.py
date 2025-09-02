from datetime import datetime, timezone, date
import pandas as pd

def now_utc():
    return datetime.now(timezone.utc)

def today_date():
    return date.today()

def normalize_license(lic):
    if lic and isinstance(lic, dict):
        return lic.get("spdx_id") or lic.get("key") or lic.get("name")
    return None
