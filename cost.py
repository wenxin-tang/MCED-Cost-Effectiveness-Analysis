from survival import survival_probability

def discount(value: float, years: float, rate: float = 0.03) -> float:
    """
    Convert a future cost to its value at the model's starting age.

    years is the number of years from the starting age to the cost.
    rate is the annual discount rate as a decimal, such as 0.03 for 3%.
    """
    return value / (1 + rate) ** years

def calculate_screening_cost(
    population_results: list[dict],
    uc_screening: dict,
    use_mced: bool = False,
    start_age: int = 50,
    uc_end_age: int = 85,
    mced_end_age: int = 79,
    mced_test_cost: float = 949,
    mced_adherence: float = 0.90,
    discount_rate: float = 0.03
) -> dict:
    """
    Calculate lifetime discounted screening costs.
    """
    uc_cost = 0.0
    mced_cost = 0.0
    for row in population_results:
        age = row["age"]
        population = row["population"]
        years = age - start_age
        # Usual care screening
        if age <= uc_end_age:
            for screening in uc_screening.values():
                annual_cost = (population * screening["eligible_fraction"] * screening["frequency"] * screening["cost"])
                uc_cost += discount(annual_cost, years, discount_rate)
        # Additional MCED screening
        if use_mced and age <= mced_end_age:
            annual_cost = (population * mced_adherence * mced_test_cost)
            mced_cost += discount(annual_cost, years, discount_rate)
    return {"uc_cost": uc_cost,"mced_cost": mced_cost,"total_cost": uc_cost + mced_cost}


def calculate_uc_fp(
    healthy: float,
    uc_screening: dict,
    workup_cost: dict
) -> tuple[float, float]:
    """
    Calculate annual usual care false positives and costs.
    """
    total_fp = 0.0
    total_cost = 0.0
    for cancer, screening in uc_screening.items():
        # Among people without cancer, 1 - specificity is the false-positive rate.
        fp = (healthy* screening["eligible_fraction"]* screening["frequency"]* (1 - screening["specificity"]))
        total_fp += fp
        total_cost += fp * workup_cost[cancer]
    return total_fp, total_cost


def calculate_mced_fp(
    healthy: float,
    workup_cost: dict,
    mced_adherence: float = 0.90,
    mced_specificity: float = 0.995,
    hematologic_fraction: float = 4 / 33
) -> tuple[float, float]:
    """
    Calculate annual MCED false positives and costs.
    """
    fp = (healthy* mced_adherence* (1 - mced_specificity))
    non_hematologic_costs = [cost for cancer, cost in workup_cost.items() 
                             if cancer not in ("lymphoma", "other")]
    mean_non_hematologic = (sum(non_hematologic_costs) / len(non_hematologic_costs))
    # Use a weighted average of the lymphoma cost and the mean for other included cancers.
    mean_fp_cost = (hematologic_fraction * workup_cost["lymphoma"]+ (1 - hematologic_fraction) * mean_non_hematologic)
    return fp, fp * mean_fp_cost

def calculate_incorrect_cso(
    age: int,
    true_positives: dict,
    workup_cost: dict,
    cso_accuracy: float = 0.887
) -> tuple[float, float]:
    """
    Calculate annual incorrect CSO events and costs.
    """
    total_incorrect = 0.0
    total_cost = 0.0
    for cancer in workup_cost:
        tp = true_positives.get((age, cancer), 0.0)
        # These are true positives for which the test points to the wrong cancer origin.
        incorrect = tp * (1 - cso_accuracy)
        alternative_costs = [cost for other, cost in workup_cost.items()
                             if other != cancer and other != "other"]
        mean_cso_cost = (sum(alternative_costs)/ len(alternative_costs))
        total_incorrect += incorrect
        total_cost += incorrect * mean_cso_cost
    return total_incorrect, total_cost


def calculate_workup_cost(
    population_results: list[dict],
    uc_screening: dict,
    workup_cost: dict,
    true_positives: dict | None = None,
    use_mced: bool = False,
    start_age: int = 50,
    uc_end_age: int = 85,
    mced_end_age: int = 79,
    discount_rate: float = 0.03
) -> dict:
    """
    Calculate lifetime diagnostic workup costs.
    """
    if use_mced and true_positives is None:
        raise ValueError("MCED true-positive data are required.")
    results = {
        "uc_fp": 0.0,
        "mced_fp": 0.0,
        "incorrect_cso": 0.0,
        "uc_fp_cost": 0.0,
        "mced_fp_cost": 0.0,
        "cso_cost": 0.0
    }
    annual_events = []
    for row in population_results:
        age = row["age"]
        years = age - start_age
        # Count all diagnosed cases before estimating who can have a false positive.
        diagnoses = row["diagnoses"]
        if isinstance(diagnoses, dict):
            diagnoses = sum(diagnoses.values())
        diagnoses += row.get("overdiagnosed", 0.0)
        healthy = max(0.0, row["population"] - diagnoses)
        uc_fp, uc_cost = 0.0, 0.0
        mced_fp, mced_cost = 0.0, 0.0
        incorrect, cso_cost = 0.0, 0.0
        # Usual care false positives
        if start_age <= age <= uc_end_age:
            uc_fp, uc_cost = calculate_uc_fp(healthy, uc_screening, workup_cost)
        # Additional MCED events
        if use_mced and start_age <= age <= mced_end_age:
            mced_fp, mced_cost = calculate_mced_fp(healthy, workup_cost)
            incorrect, cso_cost = calculate_incorrect_cso(age, true_positives, workup_cost)
        # Accumulate events
        results["uc_fp"] += uc_fp
        results["mced_fp"] += mced_fp
        results["incorrect_cso"] += incorrect
        # Accumulate discounted costs
        results["uc_fp_cost"] += discount(uc_cost, years, discount_rate)
        results["mced_fp_cost"] += discount(mced_cost, years, discount_rate)
        results["cso_cost"] += discount(cso_cost, years, discount_rate)
        annual_events.append({
            "age": age,
            "uc_fp": uc_fp,
            "mced_fp": mced_fp,
            "incorrect_cso": incorrect})
    results["total_cost"] = (
        results["uc_fp_cost"]
        + results["mced_fp_cost"]
        + results["cso_cost"])
    results["annual_events"] = annual_events
    return results



def calculate_treatment_cost(
    records: list[dict],
    treatment_cost: dict,
    start_age: int = 50,
    discount_rate: float = 0.03,
    max_age: int = 100
) -> dict:
    """
    Calculate discounted cancer treatment costs.
    """
    total_cost = 0.0
    stage_costs = {stage: 0.0 for stage in range(1, 5)}
    cancer_costs = {}
    overdiagnosis_cost = 0.0
    for row in records:
        cancer = row["cancer"]
        stage = row["stage"]
        age = row["age"]
        cases = row["cases"]
        annual_costs = treatment_cost[(cancer, stage)]
        patient_cost = 0.0
        for t, annual_cost in enumerate(annual_costs):
            # Stop accumulating costs at the maximum age
            if age + t >= max_age:
                break
            # Estimate how many cases are still alive to incur this year's treatment cost.
            alive_probability = survival_probability(row, t)
            expected_cost = cases * alive_probability * annual_cost
            # Discount from the model start, including the years before diagnosis.
            patient_cost += discount(expected_cost,age - start_age + t,discount_rate)
        total_cost += patient_cost
        stage_costs[stage] += patient_cost
        cancer_costs[cancer] = (cancer_costs.get(cancer, 0.0) + patient_cost)
        if row["overdiagnosed"]:
            overdiagnosis_cost += patient_cost
    return {"total_cost": total_cost,
            "stage_costs": stage_costs,
            "cancer_costs": cancer_costs,
            "overdiagnosis_cost": overdiagnosis_cost}