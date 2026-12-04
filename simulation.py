# Author: Wenxin
# AI assistance: Code organization and output formatting.
import random
from load_data import load_incidence,load_mortality,load_stage_shift,load_dwell_time,load_uc_screening,load_sensitivity,load_workup_cost,load_survival,load_treatment_cost,load_baseline_utility,load_cancer_utility
from usual_care import simulate_usual_care,summarize_diagnoses
from MCED import build_time_shift_distributions,simulate_mced,simulate_overdiagnosis,track_mced_population,summarize_mced_diagnoses,count_stage_shifted_cases,estimate_true_positives
from interception import build_same_stage_probabilities
from survival import build_diagnosis_records
from cost import calculate_screening_cost,calculate_workup_cost,calculate_treatment_cost
from health import calculate_life_years,calculate_qalys
from cost_effectiveness import calculate_icer

def load_inputs() -> dict:
    """
    Load input data and precompute screening distributions.
    """
    random.seed(15)
    inputs = {
        "incidence": load_incidence("data/incidence.csv"),
        "mortality": load_mortality("data/mortality.csv"),
        "stage_shift": load_stage_shift("data/stage_shift.csv"),
        "dwell_time": load_dwell_time("data/dwell_time.csv"),
        "uc_screening": load_uc_screening("data/usual_care_screening.csv"),
        "sensitivity": load_sensitivity("data/sensitivity.csv"),
        "workup_cost": load_workup_cost("data/workup_cost.csv"),
        "survival": load_survival("data/survival.csv"),
        "treatment_cost": load_treatment_cost("data/treatment_cost.csv"),
        "baseline_utility": load_baseline_utility("data/baseline_utility.csv"),
        "cancer_utility": load_cancer_utility("data/cancer_utility.csv")
    }
    inputs["distributions"] = build_time_shift_distributions(
        inputs["stage_shift"],
        inputs["dwell_time"]
    )
    inputs["same_stage_probabilities"] = build_same_stage_probabilities(
        inputs["sensitivity"],
        inputs["dwell_time"]
    )
    return inputs

def adjust_incidence(
    incidence: dict,
    risk_multiplier: float = 1.0
) -> dict:
    """
    Adjust cancer incidence according to baseline cancer risk.
    """
    if risk_multiplier <= 0:
        raise ValueError("Risk multiplier must be positive.")
    adjusted_incidence = {}
    for key, rate in incidence.items():
        adjusted_incidence[key] = rate * risk_multiplier
    return adjusted_incidence
    
def run_simulation(
    inputs: dict,
    risk_multiplier: float = 1.0
) -> dict:
    """Run the complete MCED cost-effectiveness simulation."""
    # Adjust baseline cancer incidence
    incidence = adjust_incidence(inputs["incidence"],risk_multiplier)

    # Usual care simulation
    uc_results = simulate_usual_care(incidence,inputs["mortality"])
    cohort_size = uc_results[0]["population"]

    # MCED simulation
    mced_results = simulate_mced(uc_results,inputs["stage_shift"],inputs["dwell_time"],distributions=inputs["distributions"])
    overdiagnosed_results = simulate_overdiagnosis(uc_results,inputs["stage_shift"],inputs["dwell_time"],distributions=inputs["distributions"])
    mced_population = track_mced_population(uc_results,mced_results,overdiagnosed_results)

    # Diagnosis summary
    uc_totals = summarize_diagnoses(uc_results)
    mced_totals = summarize_mced_diagnoses(mced_results)
    true_positives = estimate_true_positives(mced_results,overdiagnosed_results,inputs["same_stage_probabilities"])

    # Screening costs
    uc_cost = calculate_screening_cost(uc_results,inputs["uc_screening"],use_mced=False)
    mced_cost = calculate_screening_cost(mced_population,inputs["uc_screening"],use_mced=True)

    # Diagnostic workup costs
    uc_workup = calculate_workup_cost(uc_results,inputs["uc_screening"],inputs["workup_cost"])
    mced_workup = calculate_workup_cost(mced_population,inputs["uc_screening"],inputs["workup_cost"],true_positives=true_positives,use_mced=True)

    # Standardized diagnosis records
    uc_records = build_diagnosis_records(uc_results,inputs["survival"])
    mced_records = build_diagnosis_records(uc_results,inputs["survival"],mced_results,overdiagnosed_results)

    # Cancer treatment costs
    uc_treatment = calculate_treatment_cost(uc_records,inputs["treatment_cost"])
    mced_treatment = calculate_treatment_cost(mced_records,inputs["treatment_cost"])

    # Total costs
    uc_total_cost = (uc_cost["total_cost"]+ uc_workup["total_cost"]+ uc_treatment["total_cost"])
    mced_total_cost = (mced_cost["total_cost"]+ mced_workup["total_cost"]+ mced_treatment["total_cost"])

    # Life years
    uc_ly = calculate_life_years(uc_results,uc_records,cohort_size)
    mced_ly = calculate_life_years(mced_population,mced_records,cohort_size)

    # Quality-adjusted life years
    uc_qaly = calculate_qalys(uc_results,uc_records,inputs["baseline_utility"],inputs["cancer_utility"],uc_workup["annual_events"],cohort_size)
    mced_qaly = calculate_qalys(mced_population,mced_records,inputs["baseline_utility"],inputs["cancer_utility"],mced_workup["annual_events"],cohort_size)

    # Cost-effectiveness analysis
    cea_results = calculate_icer(uc_total_cost / cohort_size,mced_total_cost / cohort_size,uc_qaly["qaly_per_person"],mced_qaly["qaly_per_person"])

    return {
        "risk_multiplier": risk_multiplier,
        "cohort_size": cohort_size,

        "uc_results": uc_results,
        "mced_results": mced_results,
        "mced_population": mced_population,
        "overdiagnosed_results": overdiagnosed_results,

        "uc_totals": uc_totals,
        "mced_totals": mced_totals,
        "stage_shifted_cases": count_stage_shifted_cases(mced_results),
        "overdiagnosed_cases": sum(
            row["cases"] for row in overdiagnosed_results
        ),
        "true_positives": true_positives,

        "uc_cost": uc_cost,
        "mced_cost": mced_cost,
        "uc_workup": uc_workup,
        "mced_workup": mced_workup,
        "uc_treatment": uc_treatment,
        "mced_treatment": mced_treatment,
        "uc_total_cost": uc_total_cost,
        "mced_total_cost": mced_total_cost,

        "uc_ly": uc_ly,
        "mced_ly": mced_ly,
        "uc_qaly": uc_qaly,
        "mced_qaly": mced_qaly,
        "cea_results": cea_results
    }