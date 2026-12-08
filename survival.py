import math
from load_data import get_age_group


def get_mean_survival(
    cancer: str,
    clinical_age: int,
    stage: int,
    survival: dict
) -> float:
    """
    Retrieve age- and stage-specific mean survival.
    """
    age_group = get_age_group(clinical_age)
    return survival[(cancer, age_group, stage)]


def build_diagnosis_records(
    uc_results: list[dict],
    survival: dict,
    mced_results: list[dict] | None = None,
    overdiagnosed_results: list[dict] | None = None
) -> list[dict]:
    """
    Standardize diagnosis records for economic evaluation.
    """
    records = []
    # Usual care
    if mced_results is None:
        for row in uc_results:
            age = row["age"]
            for (cancer, stage), cases in row["diagnoses"].items():
                records.append({
                    "cancer": cancer,
                    "stage": stage,
                    "age": age,
                    "clinical_age": age,
                    "cases": cases,
                    "lead_time": 0,
                    "mean_survival": get_mean_survival(
                        cancer, age, stage, survival
                    ),
                    "overdiagnosed": False
                })
    # MCED + usual care
    else:
        for row in mced_results:
            cancer = row["cancer"]
            stage = row["mced_stage"]
            age = row["mced_age"]
            clinical_age = row["uc_age"]
            records.append({
                "cancer": cancer,
                "stage": stage,
                "age": age,
                "clinical_age": clinical_age,
                "cases": row["cases"],
                "lead_time": clinical_age - age,
                "mean_survival": get_mean_survival(
                    cancer, clinical_age, stage, survival
                ),
                "overdiagnosed": False
            })
    # Overdiagnosed cancers
    for row in overdiagnosed_results or []:
        age = row["mced_age"]
        death_age = row["death_age"]
        records.append({
            "cancer": row["cancer"],
            "stage": row["mced_stage"],
            "age": age,
            "clinical_age": None,
            "cases": row["cases"],
            "lead_time": 0,
            "mean_survival": death_age - age + 0.5,
            "overdiagnosed": True
        })
    return records


def survival_probability(record: dict,years: float) -> float:
    """
    Estimate survival probability after diagnosis.
    """
    if years < 0:
        raise ValueError("Years must be non-negative.")
    mean = record["mean_survival"]
    # Overdiagnosis: fixed original death age
    if record["overdiagnosed"]:
        return 1.0 if years < mean else 0.0
    # No deaths during lead time
    lead_time = record["lead_time"]
    if years <= lead_time:
        return 1.0
    # Exponential survival approximation
    if mean <= 0:
        raise ValueError("Mean survival must be positive.")
    return math.exp(-(years - lead_time) / mean)