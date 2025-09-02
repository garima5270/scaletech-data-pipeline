from pydantic import BaseModel, ConfigDict, field_validator

class GithubRow(BaseModel):
    model_config = ConfigDict(extra="ignore")
    CANONICAL_NAME: str
    REPO_FULL_NAME: str | None = None
    STARS: int | None = None
    FORKS: int | None = None
    OPEN_ISSUES: int | None = None
    WATCHERS: int | None = None
    DEFAULT_BRANCH: str | None = None
    LICENSE: str | None = None
    PRIMARY_LANGUAGE: str | None = None

    @field_validator("STARS","FORKS","OPEN_ISSUES","WATCHERS")
    @classmethod
    def non_negative(cls, v):
        if v is not None:
            assert v >= 0
        return v

class PypiRow(BaseModel):
    model_config = ConfigDict(extra="ignore")
    CANONICAL_NAME: str
    PACKAGE_NAME: str | None = None
    VERSION: str | None = None
    RELEASE_COUNT: int | None = None
    DOWNLOADS_LAST_30D: int | None = None

def validate_records(model, records: list[dict]) -> list[dict]:
    return [model(**r).model_dump() for r in records]
