import pandas as pd
from typing import List, Dict
from ..utils import normalize_license, today_date, now_utc

def to_github_df(rows: List[Dict]) -> pd.DataFrame:
    df = pd.DataFrame(rows)
    if df.empty:
        return df

    df.rename(columns={
        "canonical_name": "CANONICAL_NAME",
        "repo_full_name": "REPO_FULL_NAME",
        "stargazers_count": "STARS",
        "forks_count": "FORKS",
        "open_issues_count": "OPEN_ISSUES",
        "subscribers_count": "WATCHERS",
        "default_branch": "DEFAULT_BRANCH",
        "language": "PRIMARY_LANGUAGE",
        "topics": "TOPICS",
        "pushed_at": "PUSHED_AT",
        "created_at": "CREATED_AT",
        "updated_at": "UPDATED_AT",
    }, inplace=True)

    df.insert(0, "AS_OF_DATE", today_date())
    df["PULLED_AT"] = now_utc()
    df["LICENSE"] = df["license"].map(normalize_license)
    df["LATEST_RELEASE_AT"] = pd.NaT
    for c in ("PUSHED_AT", "CREATED_AT", "UPDATED_AT", "LATEST_RELEASE_AT"):
        df[c] = pd.to_datetime(df[c], utc=True, errors="coerce")

    df = df.where(pd.notnull(df), None)
    keep = [
        "AS_OF_DATE","CANONICAL_NAME","REPO_FULL_NAME","STARS","FORKS","OPEN_ISSUES","WATCHERS",
        "DEFAULT_BRANCH","LICENSE","PRIMARY_LANGUAGE","TOPICS",
        "LATEST_RELEASE_AT","PULLED_AT","PUSHED_AT","CREATED_AT","UPDATED_AT","raw"
    ]
    return df[keep].rename(columns={"raw": "RAW_JSON"})

def to_pypi_df(rows: List[Dict]) -> pd.DataFrame:
    df = pd.DataFrame(rows)
    if df.empty:
        return df

    df.rename(columns={
        "canonical_name": "CANONICAL_NAME",
        "package_name": "PACKAGE_NAME",
        "version": "VERSION",
        "release_count": "RELEASE_COUNT",
    }, inplace=True)

    df.insert(0, "AS_OF_DATE", today_date())
    df["PULLED_AT"] = now_utc()
    df["LATEST_RELEASE_AT"] = pd.to_datetime(df.get("latest_release_at"), utc=True, errors="coerce")
    if "DOWNLOADS_LAST_30D" not in df.columns:
        df["DOWNLOADS_LAST_30D"] = pd.NA

    df = df.where(pd.notnull(df), None)
    keep = [
        "AS_OF_DATE","CANONICAL_NAME","PACKAGE_NAME","VERSION","RELEASE_COUNT","DOWNLOADS_LAST_30D",
        "LATEST_RELEASE_AT","PULLED_AT","raw"
    ]
    return df[keep].rename(columns={"raw": "RAW_JSON"})
