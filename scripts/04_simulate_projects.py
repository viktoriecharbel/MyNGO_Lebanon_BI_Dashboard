"""
This script reads population_summary_clean.csv, population_age_pyramid.csv
It creates projects, indicators, targets and targets per year
Targets are based on the project's start-year population, and a project's length only affects the yearly split, not the total.
It establishes the necessary details for projects, to serve as simulated projects for the dashboard.
"""

#### --------- CONFIG (imports, paths, constants)------ ####
from pathlib import Path
import pandas as pd

pd.set_option("display.max_columns", None)
pd.set_option("display.width", None)

BASE_DIR = Path(__file__).resolve().parent.parent
OUTPUT_DIR = BASE_DIR / "data" / "clean"

PROJECTS = [
    {
        "ProjectID": "P01",
        "ProjectName": "Community-Based Child Protection in Akkar",
        "Sector": "Child Protection",
        "Donor": "DonorA",
        "StartDate": "2025-01-01",
        "EndDate": "2026-12-31"
    },{
        "ProjectID": "P02",
        "ProjectName": "Community-Based GBV Prevention and Response in Hermel",
        "Sector": "GBV",
        "Donor": "DonorA",
        "StartDate": "2026-01-01",
        "EndDate": "2027-12-31"
    },{
        "ProjectID": "P03",
        "ProjectName": "Education Project in Bekaa",
        "Sector": "Education",
        "Donor": "DonorB",
        "StartDate": "2025-06-01",
        "EndDate": "2026-06-30"
    },{
        "ProjectID": "P04",
        "ProjectName": "Community-Based Child Protection in Bekaa",
        "Sector": "Child Protection",
        "Donor": "DonorC",
        "StartDate": "2026-02-01",
        "EndDate": "2027-02-28"
    },{
        "ProjectID": "P05",
        "ProjectName": "Community-Based Child Protection in Hermel",
        "Sector": "Child Protection",
        "Donor": "DonorD",
        "StartDate": "2026-07-01",
        "EndDate": "2028-12-31"
    },{
        "ProjectID": "P06",
        "ProjectName": "Community-Based GBV Response and Prevention in South Lebanon",
        "Sector": "GBV",
        "Donor": "DonorD",
        "StartDate": "2026-07-01",
        "EndDate": "2028-12-31"
    },{
        "ProjectID": "P07",
        "ProjectName": "Community-Based GBV Response and Prevention in Bekaa",
        "Sector": "GBV",
        "Donor": "DonorA",
        "StartDate": "2026-05-01",
        "EndDate": "2027-05-31"
    },{
        "ProjectID": "P08",
        "ProjectName": "Community-Based GBV Response and Prevention in Akkar",
        "Sector": "GBV",
        "Donor": "DonorD",
        "StartDate": "2025-01-01",
        "EndDate": "2026-12-31"
    },{
        "ProjectID": "P09",
        "ProjectName": "Education Project in South Lebanon",
        "Sector": "Education",
        "Donor": "DonorD",
        "StartDate": "2025-01-01",
        "EndDate": "2027-12-31"
    },{
        "ProjectID": "P10",
        "ProjectName": "MHPSS in South Lebanon",
        "Sector": "MHPSS",
        "Donor": "DonorD",
        "StartDate": "2025-05-01",
        "EndDate": "2027-05-31"
    },{
        "ProjectID": "P11",
        "ProjectName": "MHPSS in Akkar",
        "Sector": "MHPSS",
        "Donor": "DonorD",
        "StartDate": "2025-09-01",
        "EndDate": "2026-09-30"
    },{
        "ProjectID": "P12",
        "ProjectName": "Child Protection in South Lebanon",
        "Sector": "Child Protection",
        "Donor": "DonorD",
        "StartDate": "2025-01-01",
        "EndDate": "2027-12-31"
    },
]

INDIVIDUALS = "Individuals"
SERVICES = "Services"

SECTOR_INDICATORS = {
    "Child Protection":
        [
            ("# children accessing case management", INDIVIDUALS, 0.005),
            ("# case management follow-up visits conducted", SERVICES, 0.02),
            ("# child-friendly space activity sessions held", SERVICES, 0.0005),
            ("# parenting sessions held", SERVICES, 0.0003)
        ],
    "GBV":
        [
            ("# individuals accessing GBV case management", INDIVIDUALS, 0.001),
            ("# case management follow-up visits conducted", SERVICES, 0.003),
            ("# individuals receiving Cash for Protection", INDIVIDUALS, 0.0005),
            ("# cash distribution follow-ups conducted", SERVICES, 0.001)
        ],
    "Education":
        [
            ("# students attending daily classes", INDIVIDUALS, 0.01),
            ("# students receiving in-kind educational items", INDIVIDUALS, 0.008),
            ("# remedial classes conducted", SERVICES, 0.001),
            ("# monitoring missions conducted to educational facilities", SERVICES, 0.0001)
        ],
    "MHPSS":
        [
            ("# individuals accessing individual therapy sessions", INDIVIDUALS, 0.001),
            ("# group PSS activities conducted", SERVICES, 0.0005),
            ("# individuals receiving group PSS sessions", INDIVIDUALS, 0.003),
            ("# individuals referred to specialised mental health services", INDIVIDUALS, 0.0003)
        ]
}

PROJECT_DISTRICTS = {
    "P01": ["Akkar"],
    "P02": ["El Hermel","Baalbek"],
    "P03": ["West Bekaa"],
    "P04": ["West Bekaa", "Zahle"],
    "P05": ["El Hermel"],
    "P06": ["Saida"],
    "P07": ["West Bekaa"],
    "P08": ["Akkar"],
    "P09": ["Saida"],
    "P10": ["Saida"],
    "P11": ["Akkar"],
    "P12": ["Saida", "Sour"],
}

CHILDREN = ['0-4', '5-9', '10-14']
CHILD_SECTORS = ["Child Protection", "Education"]
RATE_EXCEPTIONS = {}

##### ------ FUNCTIONS------- ###
def build_projects():
    """
    Creates dataframe containing project details (Project ID, Project Names, Sector, Donor, StartDate, EndDate)
    :return: df_projects
    """
    df_projects = pd.DataFrame(PROJECTS)
    df_projects["StartDate"] = pd.to_datetime(df_projects["StartDate"])
    df_projects["EndDate"] = pd.to_datetime(df_projects["EndDate"])

    return df_projects

def build_indicators(df_projects):
    """
    Creates a dataframe with one row per project indicator: IndicatorID, ProjectID, IndicatorText, CountingUnit,
    DefaultRate
    :return: df_indicators
    """
    templates = pd.DataFrame(
        [(sector, text, unit, rate)
         for sector, items in SECTOR_INDICATORS.items()
         for text, unit, rate in items],
        columns=["Sector", "IndicatorText", "CountingUnit", "DefaultRate"],
    )

    df = df_projects[["ProjectID", "Sector"]].merge(templates, on="Sector", how="left")

    df["IndicatorID"] = (
        df["ProjectID"] + "-I"
        + (df.groupby("ProjectID").cumcount() + 1).astype(str).str.zfill(2)
    )
    df_indicators = df[["IndicatorID", "ProjectID", "IndicatorText", "CountingUnit", "DefaultRate"]]
    return df_indicators

def round_target(value):
    """
    Rounds values over 10 to the nearest 10, and values below ten to the closest integer
    Small values floored at 1, to avoid division by 0
    :param value: raw target (population x rate)
    :return: rounded target as an int
    """
    if pd.isna(value):
        raise ValueError(
            f"Cannot compute a target from a missing value ({value})"
        )
    if value >= 10:
        return int(round(value, -1))
    else:
        return int(max(round(value), 1))

def build_targets(df_indicators, df_projects, df_districts, children_share):
    """
    Creates the targets table: one row per indicator and district, with the rounded target value,
    TargetValue is the project total target, with a base taken from start-year population
    (IndicatorID, District, TargetValue).
    :return: df_targets
    """
    targets = pd.DataFrame(
        [(project_id, district)
         for project_id, district_list in PROJECT_DISTRICTS.items()
         for district in district_list],
        columns=["ProjectID","District"]
    )
    df = df_indicators[["IndicatorID", "ProjectID"]].merge(targets, on="ProjectID", how="left")
    df = df.merge(df_projects[["ProjectID", "Sector", "StartDate"]], on="ProjectID", how="left")
    df["Year"] = df["StartDate"].dt.year
    df = df.merge(df_districts[["District","Year", "Total Population"]],
                  on=["District", "Year"], how="left").drop(columns="Year")
    df["ChildrenShare"] = df["District"].map(children_share)
    df["Base"] = df["Total Population"]
    child_rows = df["Sector"].isin(CHILD_SECTORS)
    df.loc[child_rows, "Base"] = df.loc[child_rows, "Total Population"] * df.loc[child_rows, "ChildrenShare"]
    df = df.merge(df_indicators[["IndicatorID", "DefaultRate"]], on=["IndicatorID"], how="left")
    df["Rate"] = df["IndicatorID"].map(RATE_EXCEPTIONS).fillna(df["DefaultRate"])
    df["RawTarget"] = df["Base"] * df["Rate"]
    df["TargetValue"] = df["RawTarget"].apply(round_target)
    df_targets = df[["IndicatorID", "District", "TargetValue"]]

    return df_targets

def build_children_share(df_pyramid):
    '''
    Calculates a share of children in total population per district
    :param df_pyramid: takes data from population_age_pyramid_clean.csv
    :return: children share as float
    '''
    children_data = df_pyramid["Age Group"].isin(CHILDREN)
    children_per_district = df_pyramid[children_data].groupby("District")["Population"].sum()
    total_per_district = df_pyramid.groupby("District")["Population"].sum()
    children_share = children_per_district / total_per_district
    return children_share

def build_project_years(df_projects):
    """
    One row per project and calendar year, with the number of months
    the project is active in that year (ProjectID, Year, Months).
    :return: df_years
    """
    rows = [
        (project_id, month)
        for project_id, start, end in zip(df_projects["ProjectID"], df_projects["StartDate"], df_projects["EndDate"])
        for month in pd.date_range(start, end, freq="MS")
    ]

    df_months = pd.DataFrame(rows, columns=["ProjectID", "Month"])
    df_months["Year"] = df_months["Month"].dt.year
    df_years = df_months.groupby(["ProjectID", "Year"]).size().reset_index(name="Months")
    return df_years

def build_targets_by_year(df_targets, df_indicators, df_projects):
    """
    Splits each total target into calendar years, in proportion to the months the project is active in each year.
    Rounded on the running total, yearly values always add up exactly to TargetValue.
    :return: df_targets_by_year (IndicatorID, District, Year, YearTarget)
    """
    df_years = build_project_years(df_projects)
    df_years["TotalMonths"] = df_years.groupby("ProjectID")["Months"].transform("sum")

    df = df_targets.merge(df_indicators[["IndicatorID", "ProjectID"]], on="IndicatorID", how="left")
    df = df.merge(df_years, on="ProjectID", how="left")

    keys = ["IndicatorID", "District"]
    df = df.sort_values(keys + ["Year"])
    df["CumMonths"] = df.groupby(keys)["Months"].cumsum()
    df["CumTarget"] = (df["TargetValue"] * df["CumMonths"] / df["TotalMonths"]).round().astype(int)
    df["YearTarget"] = df["CumTarget"] - df.groupby(keys)["CumTarget"].shift(fill_value=0)

    return df[keys + ["Year", "YearTarget"]].reset_index(drop=True)

####### ---------  VALIDATION FUNCTIONS ----------#####
def validate(df_projects, df_indicators, df_targets, districts_list, df_children_share, df_districts, df_targets_by_year):
    """Stop script if the tables break any of the following rules."""

    expected_rows =\
        df_indicators["ProjectID"].map({project: len(districts) for project, districts
                                        in PROJECT_DISTRICTS.items()}).sum()
    sums = df_targets_by_year.groupby(["IndicatorID", "District"])["YearTarget"].sum().reset_index()
    compare = df_targets[["IndicatorID", "District", "TargetValue"]].merge(sums, on=["IndicatorID", "District"],
                                                                           how="left")
    checks = [
        (not df_districts.duplicated(subset=["District", "Year"]).any(),
         "Population data has repeated District and Year rows"),
        (len(set(PROJECT_DISTRICTS) - set(df_projects["ProjectID"])) == 0,
         "Key in PROJECT_DISTRICTS that is not a real project"),
        (df_projects["ProjectID"].is_unique, "Duplicate ProjectID"),
        (df_projects["Sector"].isin(list(SECTOR_INDICATORS)).all(), "Sector with no indicator template"),
        ((df_projects["EndDate"] > df_projects["StartDate"]).all(), "EndDate is not after StartDate"),
        ((df_projects["StartDate"].dt.is_month_start).all(), "StartDate is not the 1st of a month"),
        ((df_projects["EndDate"].dt.is_month_end).all(), "EndDate is not a month end"),

        (df_indicators["IndicatorText"].notna().all(), "Missing IndicatorText"),
        (df_indicators["IndicatorID"].is_unique, "Duplicate IndicatorID"),
        (df_indicators["CountingUnit"].isin([INDIVIDUALS, SERVICES]).all(), "Unknown CountingUnit"),
        (not df_indicators.duplicated(subset=["ProjectID", "IndicatorText"]).any(),
         "Repeated indicator text within a project"),
        (df_indicators["DefaultRate"].notna().all(), "Missing DefaultRate"),
        (((df_indicators["DefaultRate"] > 0) & (df_indicators["DefaultRate"] < 0.05)).all(),
         "DefaultRate outside 0 to 0.05"),

        (df_targets["District"].notna().all(), "Target with no district (project missing from PROJECT_DISTRICTS)"),
        (df_targets["District"].isin(districts_list).all(), "Unknown District"),
        (df_targets["TargetValue"].notna().all(), "Target with no TargetValue"),
        ((len(df_targets) == expected_rows), "target rows don't match indicators x districts"),
        (((df_targets["TargetValue"] >= 1)).all(), "Target value needs to be at least 1"),
        (not df_targets.duplicated(subset=["IndicatorID", "District"]).any(),
         "Repeated IndicatorID and District pair"),

        (df_children_share.notna().all(), "Missing children share"),
        (((df_children_share > 0) & ( df_children_share < 1)).all(), "The children_share is not between 0 and 1"),

        ((df_targets_by_year["YearTarget"] >= 0).all(), "YearTarget is lower than 0"),
        ((compare["YearTarget"] == compare["TargetValue"]).all(), "Yearly targets don't add up to the total target")

    ]
    failures = [message for passed, message in checks if not passed]
    if failures:
        raise ValueError("Validation failed:\n- " + "\n- ".join(failures))

######------SCRIPT-------#####
if __name__ == "__main__":
    # Requires population_summary_clean.csv, which is produced by 02_clean_population.py
    df_districts = pd.read_csv(OUTPUT_DIR/"population_summary_clean.csv")
    districts_list = sorted(df_districts["District"].unique())
    df_pyramid = pd.read_csv(OUTPUT_DIR / "population_age_pyramid_clean.csv")
    df_projects = build_projects()
    df_indicators = build_indicators(df_projects)
    df_children_share = build_children_share(df_pyramid)
    df_targets = build_targets(df_indicators, df_projects, df_districts, df_children_share)
    df_targets_by_year = build_targets_by_year(df_targets, df_indicators, df_projects)
    validate(df_projects, df_indicators, df_targets, districts_list, df_children_share, df_districts, df_targets_by_year)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    tables = {"projects": df_projects,
              "indicators": df_indicators.drop(columns="DefaultRate"),
              "targets": df_targets, 
              "targets_by_year" : df_targets_by_year,
              }
    for name, df in tables.items():
        df.to_csv(OUTPUT_DIR / f"{name}.csv", index=False)
        print(f"Saved {name}.csv ({len(df)} rows)")