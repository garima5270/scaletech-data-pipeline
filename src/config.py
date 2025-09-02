import os, yaml
from dotenv import load_dotenv
from pathlib import Path

load_dotenv()

ROOT = Path(__file__).resolve().parents[1]

def load_tech_catalog():
    with open(ROOT / "config" / "tech_catalog.yml", "r", encoding="utf-8") as f:
        return yaml.safe_load(f)["technologies"]

class Settings:
    GITHUB_TOKEN = os.getenv("GITHUB_TOKEN", "")
    # Snowflake
    SNOWFLAKE_ACCOUNT   = os.getenv("SNOWFLAKE_ACCOUNT")
    SNOWFLAKE_USER      = os.getenv("SNOWFLAKE_USER")
    SNOWFLAKE_PASSWORD  = os.getenv("SNOWFLAKE_PASSWORD")
    SNOWFLAKE_WAREHOUSE = os.getenv("SNOWFLAKE_WAREHOUSE", "COMPUTE_WH")
    SNOWFLAKE_DATABASE  = os.getenv("SNOWFLAKE_DATABASE", "DE_TECH")
    SNOWFLAKE_SCHEMA    = os.getenv("SNOWFLAKE_SCHEMA", "PUBLIC")
    SNOWFLAKE_ROLE      = os.getenv("SNOWFLAKE_ROLE", "ACCOUNTADMIN")
