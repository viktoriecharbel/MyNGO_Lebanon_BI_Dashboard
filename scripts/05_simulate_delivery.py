#### --------- CONFIG (imports, paths, constants)------ ####
from pathlib import Path
import pandas as pd

pd.set_option("display.max_columns", None)
pd.set_option("display.width", None)

BASE_DIR = Path(__file__).resolve().parent.parent
OUTPUT_DIR = BASE_DIR / "data" / "clean"

REPORTING_END_OVERRIDE = "2026-08-29"
####------ FUNCTIONS ---------###
def load_inputs():
    df_projects = pd.read_csv(OUTPUT_DIR / "projects.csv", parse_dates=["StartDate", "EndDate"])
    df_indicators = pd.read_csv(OUTPUT_DIR / "indicators.csv")
    df_targets = pd.read_csv(OUTPUT_DIR / "targets.csv")
    df_targets_by_year = pd.read_csv(OUTPUT_DIR / "targets_by_year.csv")
    return df_projects, df_indicators, df_targets, df_targets_by_year

def get_reporting_end():
    """Last full month of data, unless REPORTING_END_OVERRIDE is set."""
    if REPORTING_END_OVERRIDE is not None:
        return pd.Timestamp(REPORTING_END_OVERRIDE)
    today = pd.Timestamp.today().normalize()
    first_of_month = today.replace(day=1)
    reporting_end = first_of_month - pd.Timedelta(days=1)  # the last full month of data
    return reporting_end
#### -------- SCRIPT -------- ###
if __name__ == "__main__":
    df_projects, df_indicators, df_targets, df_targets_by_year = load_inputs()
    reporting_end = get_reporting_end()
    for name, df in {"projects": df_projects,
              "indicators": df_indicators,
              "targets": df_targets,
              "targets_by_year" : df_targets_by_year,
              }.items():
        print(name, len(df))
        print(df.head())

