# Author: Claire Kim
# AI assistance: Code organization and output formatting.

# This file loads all input data from CSV files.
# Each function reads one file and returns a dictionary.
# The other files use these dictionaries to run the model.

import csv


def load_incidence(file_path):
    """
    Load cancer incidence rates from a CSV file.

    Returns a dictionary keyed by (cancer, age group, stage).
    The value is the incidence rate per 100,000 people.
    """
    incidence = {}

    with open(file_path, "r", newline="") as file:
        reader = csv.DictReader(file)
        for row in reader:
            cancer = row["cancer_type"]
            age = int(row["age_min"])
            stage = int(row["stage"])
            rate = float(row["incidence_rate"])
            incidence[(cancer, age, stage)] = rate

    return incidence


def get_age_group(age):
    """
    Return the lower bound of the 5-year age group for an age.

    For example, age 53 returns 50, and age 67 returns 65.
    Ages 95 to 100 all return 95, the last age group.
    """
    if age < 50 or age > 100:
        raise ValueError("Age must be between 50 and 100.")
    return min((age // 5) * 5, 95)


def get_incidence_rate(incidence, cancer, age, stage):
    """
    Return the incidence rate for a cancer, age, and stage.

    First find the age group, then look up the rate
    for that cancer, age group, and stage.
    """
    age_group = get_age_group(age)
    return incidence[(cancer, age_group, stage)]


def load_mortality(file_path):
    """
    Load age-specific mortality probabilities from a CSV file.

    Returns a dictionary keyed by age.
    The value is the chance of dying in that year.
    """
    mortality = {}

    with open(file_path, "r", newline="") as file:
        reader = csv.DictReader(file)
        for row in reader:
            age = int(row["age"])
            probability = float(row["mortality_probability"])
            mortality[age] = probability

    return mortality


def load_stage_shift(file_path):
    """
    Load stage shift probabilities from a CSV file.

    Returns a dictionary keyed by
    (cancer, usual care stage, MCED stage).
    The value is the chance of shifting to that MCED stage.
    """
    stage_shift = {}

    with open(file_path, "r", newline="") as file:
        reader = csv.DictReader(file)
        for row in reader:
            cancer = row["cancer_type"]
            uc_stage = int(row["uc_stage"])
            mced_stage = int(row["mced_stage"])
            probability = float(row["probability"])
            stage_shift[(cancer, uc_stage, mced_stage)] = probability

    return stage_shift


def load_dwell_time(file_path, scenario="base"):
    """
    Load cancer stage dwell times from a CSV file.

    Dwell time is how long a cancer stays in one stage.
    scenario can be "base" or "fast".
    Returns a dictionary keyed by (cancer, stage).
    """
    dwell_time = {}

    if scenario not in ["base", "fast"]:
        raise ValueError("Invalid dwell time scenario.")

    with open(file_path, "r", newline="") as file:
        reader = csv.DictReader(file)
        for row in reader:
            cancer = row["cancer_type"]
            stage = int(row["stage"])
            years = float(row[scenario + "_years"])
            dwell_time[(cancer, stage)] = years

    return dwell_time


def load_uc_screening(file_path):
    """
    Load usual care screening details from a CSV file.

    Returns a dictionary keyed by cancer.
    Each value has the screening cost, how often
    screening happens, the specificity, and the
    fraction of people who are eligible.
    """
    screening = {}

    with open(file_path, "r", newline="") as file:
        reader = csv.DictReader(file)
        for row in reader:
            cancer = row["cancer_type"]
            screening[cancer] = {
                "cost": float(row["screening_cost"]),
                "frequency": float(row["compliance_frequency"]),
                "specificity": float(row["specificity"]),
                "eligible_fraction": float(row["eligible_fraction"])
            }

    return screening


def load_sensitivity(file_path):
    """
    Load MCED sensitivity from a CSV file.

    Returns a dictionary keyed by (cancer, stage).
    The value is the chance MCED detects a cancer
    at that stage.
    """
    sensitivity = {}

    with open(file_path, "r", newline="") as file:
        reader = csv.DictReader(file)
        for row in reader:
            cancer = row["cancer_type"]
            for stage in range(1, 5):
                column = "stage_" + str(stage)
                sensitivity[(cancer, stage)] = float(row[column])

    return sensitivity


def load_workup_cost(file_path):
    """
    Load diagnostic workup costs from a CSV file.

    Returns a dictionary keyed by cancer.
    The value is the extra cost of follow-up tests
    after a positive screening result.
    """
    workup_cost = {}

    with open(file_path, "r", newline="") as file:
        reader = csv.DictReader(file)
        for row in reader:
            cancer = row["cancer_type"]
            workup_cost[cancer] = float(row["workup_cost"])

    return workup_cost


def load_survival(file_path):
    """
    Load mean post-diagnosis survival from a CSV file.

    Returns a dictionary keyed by (cancer, age group, stage).
    The value is the mean survival in years.
    """
    survival = {}

    with open(file_path, "r", newline="") as file:
        reader = csv.DictReader(file)
        for row in reader:
            cancer = row["cancer_type"]
            age = int(row["age_min"])
            stage = int(row["stage"])
            mean_survival = float(row["mean_survival"])
            survival[(cancer, age, stage)] = mean_survival

    return survival


def load_treatment_cost(file_path):
    """
    Load annual treatment costs from a CSV file.

    Returns a dictionary keyed by (cancer, stage).
    Each value is a list of 5 costs, one for each
    year after diagnosis.
    """
    treatment_cost = {}

    with open(file_path, "r", newline="") as file:
        reader = csv.DictReader(file)
        for row in reader:
            cancer = row["cancer_type"]
            stage = int(row["stage"])
            costs = []
            for year in range(1, 6):
                column = "year_" + str(year)
                costs.append(float(row[column]))
            treatment_cost[(cancer, stage)] = costs

    return treatment_cost


def load_baseline_utility(file_path):
    """
    Load general population utility from a CSV file.

    The file gives one utility value for an age range,
    like 50 to 54. This function fills in that same
    value for every age in the range.
    Returns a dictionary keyed by age.
    """
    utility = {}

    with open(file_path, "r", newline="") as file:
        reader = csv.DictReader(file)
        for row in reader:
            age_min = int(row["age_min"])
            age_max = int(row["age_max"])
            value = float(row["utility"])
            for age in range(age_min, age_max + 1):
                utility[age] = value

    return utility


def load_cancer_utility(file_path):
    """
    Load cancer utility multipliers from a CSV file.

    Returns a dictionary keyed by (cancer, stage).
    The value lowers the baseline utility while
    a person has cancer at that stage.
    """
    cancer_utility = {}

    with open(file_path, "r", newline="") as file:
        reader = csv.DictReader(file)
        for row in reader:
            cancer = row["cancer_type"]
            for stage in range(1, 5):
                column = "stage_" + str(stage)
                cancer_utility[(cancer, stage)] = float(row[column])

    return cancer_utility
