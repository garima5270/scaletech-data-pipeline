from src.config import load_tech_catalog
from src.extract.github import extract_repo_metrics
from src.extract.pypi import extract_project_metrics
from src.transform.clean import to_github_df, to_pypi_df
from src.validate.schema import GithubRow, PypiRow, validate_records
from src.load.snowflake_load import write_df

def main() -> None:
    techs = load_tech_catalog()

    gh_rows, pypi_rows = [], []
    for t in techs:
        cn = t["canonical_name"]

        gh = extract_repo_metrics(t["github_repo"])
        gh["canonical_name"] = cn
        gh_rows.append(gh)

        pp = extract_project_metrics(t["pypi"])
        pp["canonical_name"] = cn
        pypi_rows.append(pp)

    gh_df = to_github_df(gh_rows)
    pypi_df = to_pypi_df(pypi_rows)

    # lightweight validation (raises if required fields are missing/invalid)
    validate_records(GithubRow, gh_df[[
        "CANONICAL_NAME","REPO_FULL_NAME","STARS","FORKS",
        "OPEN_ISSUES","WATCHERS","DEFAULT_BRANCH","LICENSE","PRIMARY_LANGUAGE"
    ]].to_dict("records"))
    validate_records(PypiRow, pypi_df[[
        "CANONICAL_NAME","PACKAGE_NAME","VERSION",
        "RELEASE_COUNT","DOWNLOADS_LAST_30D"
    ]].to_dict("records"))

    n_gh = write_df("TECH_DAILY_GITHUB", gh_df)
    n_pp = write_df("TECH_DAILY_PYPI", pypi_df)
    print(f"loaded github={n_gh} pypi={n_pp}")

if __name__ == "__main__":
    main()
