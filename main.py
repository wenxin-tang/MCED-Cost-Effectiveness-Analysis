# Author: Wenxin
# AI assistance: Code organization and output formatting.

import random
from load_data import load_incidence,load_mortality,load_stage_shift,load_dwell_time,load_sensitivity,load_uc_screening,load_workup_cost, load_survival, load_treatment_cost,load_baseline_utility,load_cancer_utility
from usual_care import simulate_usual_care, summarize_diagnoses
from MCED import build_time_shift_distributions,simulate_mced,simulate_overdiagnosis,track_mced_population,summarize_mced_diagnoses,count_stage_shifted_cases,estimate_true_positives
from interception import build_same_stage_probabilities
from cost import calculate_screening_cost, calculate_workup_cost, calculate_treatment_cost
from survival import build_diagnosis_records
from health import calculate_life_years, calculate_qalys
from cost_effectiveness import calculate_icer
from visualization import plot_usual_care, plot_mced, plot_economic, plot_health,plot_cost_effectiveness
from config import CSO_accuracy


def print_comparison(title: str, rows: list[tuple[str, float, float]]) -> None:
    """
    Print a comparison table for the two screening strategies.
    """
    print(f"\n{title}")
    print(f"{'Outcome':<28}{'UC':>15}{'MCED + UC':>15}")
    for label, uc, mced in rows:
        print(f"{label:<28}{uc:>15,.2f}{mced:>15,.2f}")

def main() -> None:
    random.seed(15)

    # 1. Load input data
    incidence = load_incidence("data/incidence.csv")
    mortality = load_mortality("data/mortality.csv")
    stage_shift = load_stage_shift("data/stage_shift.csv")
    dwell_time = load_dwell_time("data/dwell_time.csv")
    uc_screening = load_uc_screening("data/usual_care_screening.csv")
    sensitivity = load_sensitivity("data/sensitivity.csv")
    workup_cost = load_workup_cost("data/workup_cost.csv")
    survival = load_survival("data/survival.csv")
    treatment_cost = load_treatment_cost("data/treatment_cost.csv")
    baseline_utility = load_baseline_utility("data/baseline_utility.csv")
    cancer_utility = load_cancer_utility("data/cancer_utility.csv")

    # 2. Usual care and MCED simulations
    distributions = build_time_shift_distributions(stage_shift, dwell_time)
    uc_results = simulate_usual_care(incidence, mortality)
    mced_results = simulate_mced(uc_results, stage_shift, dwell_time, distributions=distributions)
    overdiagnosed_results = simulate_overdiagnosis(uc_results, stage_shift, dwell_time, distributions=distributions)
    mced_population = track_mced_population(uc_results, mced_results, overdiagnosed_results)
    cohort_size = uc_results[0]["population"]

    # 3. Diagnosis summary and population balance
    uc_totals = summarize_diagnoses(uc_results)
    mced_totals = summarize_mced_diagnoses(mced_results)
    accounted = 0
    for row in mced_population:
        accounted += row["diagnoses"] + row["overdiagnosed"] + row["deaths"]
    accounted += mced_population[-1]["remaining"]
    assert abs(cohort_size - accounted) < 1e-6

    # 4. MCED true positives
    same_stage_probabilities = build_same_stage_probabilities(sensitivity, dwell_time)
    true_positives = estimate_true_positives(mced_results, overdiagnosed_results, same_stage_probabilities)
    total_tp = sum(true_positives.values())

    # 5. Economic evaluation
    uc_cost = calculate_screening_cost(uc_results, uc_screening)
    mced_cost = calculate_screening_cost(mced_population, uc_screening, use_mced=True)
    uc_workup = calculate_workup_cost(uc_results, uc_screening, workup_cost)
    mced_workup = calculate_workup_cost(mced_population, uc_screening, workup_cost,true_positives=true_positives, use_mced=True)
    # Standardized diagnosis records
    uc_records = build_diagnosis_records(uc_results,survival)
    mced_records = build_diagnosis_records(uc_results,survival,mced_results,overdiagnosed_results)
    # Treatment costs
    uc_treatment = calculate_treatment_cost(uc_records,treatment_cost)
    mced_treatment = calculate_treatment_cost(mced_records,treatment_cost)
    # Total healthcare costs
    uc_total_cost = (uc_cost["total_cost"]+ uc_workup["total_cost"]+ uc_treatment["total_cost"])
    mced_total_cost = (mced_cost["total_cost"]+ mced_workup["total_cost"]+ mced_treatment["total_cost"])
    # Health outcomes
    uc_ly = calculate_life_years(uc_results,uc_records,cohort_size)
    mced_ly = calculate_life_years(mced_population,mced_records,cohort_size)
    # Quality-adjusted life years
    uc_qaly = calculate_qalys(uc_results,uc_records,baseline_utility,cancer_utility,uc_workup["annual_events"],cohort_size)
    mced_qaly = calculate_qalys(mced_population,mced_records,baseline_utility,cancer_utility,mced_workup["annual_events"],cohort_size)
    cea_results = calculate_icer(uc_total_cost / cohort_size,mced_total_cost / cohort_size,uc_qaly["qaly_per_person"],mced_qaly["qaly_per_person"])
    
    assert abs(mced_workup["incorrect_cso"] - total_tp * (1 - CSO_accuracy)) < 1e-6
    assert uc_workup["mced_fp"] == 0
    assert 0 <= uc_qaly["total_qaly"] <= uc_ly["total_ly"]
    assert 0 <= mced_qaly["total_qaly"] <= mced_ly["total_ly"]
    assert uc_qaly["screening_qaly_loss"] >= 0
    assert mced_qaly["screening_qaly_loss"] >= 0
    

    # 6. Report results
    stage_rows = []
    for stage in range(1, 5):
        stage_rows.append((f"Stage {stage}", uc_totals[stage], mced_totals[stage]))
    stage_rows.append(("Total", sum(uc_totals.values()), sum(mced_totals.values())))
    print_comparison("Ordinary cancer diagnoses", stage_rows)
    stage_rows.append(("Total", sum(uc_totals.values()), sum(mced_totals.values())))
    print_comparison("Ordinary cancer diagnoses", stage_rows)
    print(f"Stage-shifted cases: {count_stage_shifted_cases(mced_results):,.2f}")
    print(f"Overdiagnosed cases: {sum(row['cases'] for row in overdiagnosed_results):,.2f}")
    print(f"Population balance: {accounted:,.2f} / {cohort_size:,.2f}")

    print_comparison("Diagnostic events (whole cohort)", [
        ("MCED true positives", 0.0, total_tp),
        ("UC false positives", uc_workup["uc_fp"], mced_workup["uc_fp"]),
        ("MCED false positives", uc_workup["mced_fp"], mced_workup["mced_fp"]),
        ("Incorrect CSO", uc_workup["incorrect_cso"], mced_workup["incorrect_cso"]),])

    cost_rows = [
        ("UC screening", uc_cost["uc_cost"], mced_cost["uc_cost"]),
        ("MCED screening", uc_cost["mced_cost"], mced_cost["mced_cost"]),
        ("Total screening", uc_cost["total_cost"], mced_cost["total_cost"]),
        ("UC FP workup", uc_workup["uc_fp_cost"], mced_workup["uc_fp_cost"]),
        ("MCED FP workup", uc_workup["mced_fp_cost"], mced_workup["mced_fp_cost"]),
        ("Incorrect CSO workup", uc_workup["cso_cost"], mced_workup["cso_cost"]),
        ("Total workup", uc_workup["total_cost"], mced_workup["total_cost"]),]
    cost_per_person = []
    for label, uc, mced in cost_rows:
        cost_per_person.append((label, uc /cohort_size, mced/ cohort_size))
    print_comparison("Discounted costs per person ($)", cost_per_person)
    incremental_screening = (mced_cost["total_cost"] - uc_cost["total_cost"]) / cohort_size
    incremental_workup = (mced_workup["total_cost"] - uc_workup["total_cost"]) / cohort_size
    print(f"Incremental screening cost: ${incremental_screening:,.2f}")
    print(f"Incremental workup cost: ${incremental_workup:,.2f}")
    
    treatment_rows = []

    for stage in range(1, 5):
        uc_stage_cost = uc_treatment["stage_costs"][stage] / cohort_size
        mced_stage_cost = mced_treatment["stage_costs"][stage] / cohort_size
        treatment_rows.append((f"Stage {stage}", uc_stage_cost, mced_stage_cost))
    print_comparison("Treatment costs by stage per person ($)", treatment_rows)
    print_comparison("Total discounted costs per person ($)",
        [("Screening",uc_cost["total_cost"] / cohort_size,mced_cost["total_cost"] / cohort_size),
        ("Workup",uc_workup["total_cost"] / cohort_size,mced_workup["total_cost"] / cohort_size),
        ("Treatment",uc_treatment["total_cost"] / cohort_size,mced_treatment["total_cost"] / cohort_size),
        ("Total",uc_total_cost / cohort_size,mced_total_cost / cohort_size)])
    print(f"Incremental total cost: "f"${(mced_total_cost - uc_total_cost) / cohort_size:,.2f}")
    
    print_comparison("Discounted life years per person",
        [("Pre-diagnosis LY",uc_ly["pre_diagnosis_ly"] / cohort_size,mced_ly["pre_diagnosis_ly"] / cohort_size),
        ("Post-diagnosis LY",uc_ly["post_diagnosis_ly"] / cohort_size,mced_ly["post_diagnosis_ly"] / cohort_size),
        ("Total LY",uc_ly["ly_per_person"],mced_ly["ly_per_person"])])
    incremental_ly = (mced_ly["ly_per_person"]- uc_ly["ly_per_person"])

    print(f"Incremental LY: {incremental_ly:.4f}")
    
    print_comparison("Discounted QALYs per person",
        [("Pre-diagnosis QALY",uc_qaly["pre_diagnosis_qaly"] / cohort_size,mced_qaly["pre_diagnosis_qaly"] / cohort_size),
        ("Post-diagnosis QALY",uc_qaly["post_diagnosis_qaly"] / cohort_size,mced_qaly["post_diagnosis_qaly"] / cohort_size),
        ("Screening QALY loss",uc_qaly["screening_qaly_loss"] / cohort_size,mced_qaly["screening_qaly_loss"] / cohort_size),
        ("Total QALY",uc_qaly["qaly_per_person"],mced_qaly["qaly_per_person"])])

    print("\nCost-effectiveness results")
    print(f"Incremental cost: "f"${cea_results['incremental_cost']:,.2f}")
    print(f"Incremental QALY: "f"{cea_results['incremental_qaly']:.4f}")
    if cea_results["icer"] is not None:
        print(f"ICER: ${cea_results['icer']:,.2f}/QALY")
    else:
        print("ICER: undefined")
    

    # 7. Generate documentation figures
    plot_usual_care(uc_results, uc_totals)
    plot_mced(uc_results, mced_population, uc_totals, mced_totals,stage_shift, distributions)
    plot_economic(uc_cost,mced_cost,uc_workup,mced_workup,uc_treatment,mced_treatment,true_positives,cohort_size)
    plot_health(uc_ly,mced_ly,uc_qaly,mced_qaly,cohort_size)
    plot_cost_effectiveness(cea_results)


if __name__ == "__main__":
    main()
