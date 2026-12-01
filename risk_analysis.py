import csv
from pathlib import Path
import time

from simulation import load_inputs, run_simulation
from visualization import plot_risk_analysis


def run_risk_analysis(
    inputs: dict,
    risk_multipliers: list[float]
) -> list[dict]:
    """Evaluate MCED cost-effectiveness across cancer risk scenarios."""

    results = []

    for risk in risk_multipliers:

        simulation = run_simulation(inputs, risk)
        cohort_size = simulation["cohort_size"]
        cea = simulation["cea_results"]

        results.append({
            "risk_multiplier": risk,

            "uc_diagnoses": sum(
                simulation["uc_totals"].values()
            ),

            "mced_diagnoses": sum(
                simulation["mced_totals"].values()
            ),

            "uc_late_stage": (
                simulation["uc_totals"][3]
                + simulation["uc_totals"][4]
            ),

            "mced_late_stage": (
                simulation["mced_totals"][3]
                + simulation["mced_totals"][4]
            ),

            "stage_shifted_cases":
                simulation["stage_shifted_cases"],

            "overdiagnosed_cases":
                simulation["overdiagnosed_cases"],

            "true_positives": sum(
                simulation["true_positives"].values()
            ),

            "uc_cost":
                simulation["uc_total_cost"] / cohort_size,

            "mced_cost":
                simulation["mced_total_cost"] / cohort_size,

            "incremental_screening_cost": (
                simulation["mced_cost"]["total_cost"]
                - simulation["uc_cost"]["total_cost"]
            ) / cohort_size,

            "incremental_workup_cost": (
                simulation["mced_workup"]["total_cost"]
                - simulation["uc_workup"]["total_cost"]
            ) / cohort_size,

            "incremental_treatment_cost": (
                simulation["mced_treatment"]["total_cost"]
                - simulation["uc_treatment"]["total_cost"]
            ) / cohort_size,

            "uc_ly":
                simulation["uc_ly"]["ly_per_person"],

            "mced_ly":
                simulation["mced_ly"]["ly_per_person"],

            "incremental_ly": (
                simulation["mced_ly"]["ly_per_person"]
                - simulation["uc_ly"]["ly_per_person"]
            ),

            "uc_qaly":
                simulation["uc_qaly"]["qaly_per_person"],

            "mced_qaly":
                simulation["mced_qaly"]["qaly_per_person"],

            "incremental_cost": cea["incremental_cost"],
            "incremental_qaly": cea["incremental_qaly"],
            "icer": cea["icer"]
        })

    return results


def print_risk_results(results: list[dict]) -> None:
    """Print cost-effectiveness results across risk scenarios."""

    print("\nBaseline Cancer Risk Analysis")

    print(
        f"{'Risk':>8}"
        f"{'UC cases':>14}"
        f"{'Shifted cases':>16}"
        f"{'Delta cost':>14}"
        f"{'Delta QALY':>14}"
        f"{'ICER':>16}"
    )

    for row in results:

        cost = row["incremental_cost"]
        qaly = row["incremental_qaly"]
        icer = row["icer"]

        if cost <= 0 and qaly >= 0 and (cost < 0 or qaly > 0):
            icer_text = "Dominant"

        elif cost >= 0 and qaly <= 0 and (cost > 0 or qaly < 0):
            icer_text = "Dominated"

        elif icer is None:
            icer_text = "Undefined"

        else:
            icer_text = f"${icer:,.2f}"

        print(
            f"{row['risk_multiplier']:>8.2f}"
            f"{row['uc_diagnoses']:>14,.2f}"
            f"{row['stage_shifted_cases']:>16,.2f}"
            f"{cost:>14,.2f}"
            f"{qaly:>14.4f}"
            f"{icer_text:>16}"
        )


def save_risk_results(
    results: list[dict],
    filename: str = "risk_analysis.csv"
) -> None:
    """Save scenario or threshold results to a CSV file."""

    if not results:
        raise ValueError("No results to save.")

    output_dir = Path(__file__).resolve().parent / "results"
    output_dir.mkdir(parents=True, exist_ok=True)

    file_path = output_dir / filename

    with open(file_path, "w", newline="") as file:

        writer = csv.DictWriter(
            file,
            fieldnames=list(results[0].keys())
        )

        writer.writeheader()
        writer.writerows(results)


def find_risk_threshold(
    inputs: dict,
    lower: float,
    upper: float,
    wtp: float = 100_000,
    tolerance: float = 0.001
) -> float:
    """Estimate the risk threshold using ICER-based bisection."""

    if not 0 < lower < upper:
        raise ValueError("Invalid risk interval.")

    if tolerance <= 0:
        raise ValueError("Tolerance must be positive.")

    if wtp < 0:
        raise ValueError("WTP must be non-negative.")

    def evaluate(risk: float) -> float:
        result = run_simulation(inputs, risk)
        cea = result["cea_results"]

        if cea["incremental_qaly"] <= 0:
            raise ValueError("Incremental QALY must be positive.")

        icer = (
            cea["incremental_cost"]
            / cea["incremental_qaly"]
        )

        return icer - wtp

    lower_value = evaluate(lower)
    upper_value = evaluate(upper)

    if lower_value == 0:
        return lower

    if upper_value == 0:
        return upper

    if lower_value < 0 or upper_value > 0:
        raise ValueError(
            "The interval must bracket a decreasing ICER crossing."
        )

    while upper - lower > tolerance:

        middle = (lower + upper) / 2
        value = evaluate(middle)

        if value > 0:
            lower = middle
        else:
            upper = middle

    return (lower + upper) / 2


def analyze_risk_thresholds(inputs: dict) -> list[dict]:
    """Calculate and report cost-effectiveness thresholds."""

    thresholds = []

    scenarios = [
        (150_000, 0.5, 0.75),
        (100_000, 0.75, 1.0),
        (50_000, 1.0, 1.25),
        (0, 2.0, 2.5)
    ]

    print("\nCost-effectiveness thresholds")

    for wtp, lower, upper in scenarios:

        threshold = find_risk_threshold(
            inputs,
            lower,
            upper,
            wtp=wtp
        )

        result = run_simulation(inputs, threshold)
        cea = result["cea_results"]

        thresholds.append({
            "wtp": wtp,
            "risk_threshold": threshold,
            "incremental_cost": cea["incremental_cost"],
            "incremental_qaly": cea["incremental_qaly"],
            "icer": (
                cea["incremental_cost"]
                / cea["incremental_qaly"]
            )
        })

        if wtp == 0:
            print(
                f"Cost-saving threshold: "
                f"{threshold:.4f}"
            )
        else:
            print(
                f"WTP ${wtp:,.0f}/QALY: "
                f"Risk multiplier = {threshold:.4f}"
            )

    return thresholds


def main() -> None:

    total_start = time.perf_counter()

    # Load model inputs
    start = time.perf_counter()

    inputs = load_inputs()

    loading_time = time.perf_counter() - start

    # Baseline cancer risk scenarios
    risk_multipliers = [
        0.5, 0.75, 1.0, 1.25,
        1.5, 2.0, 2.5, 3.0
    ]

    # Run scenario analysis
    start = time.perf_counter()

    results = run_risk_analysis(
        inputs,
        risk_multipliers
    )

    simulation_time = time.perf_counter() - start

    print_risk_results(results)
    save_risk_results(results)

    # Generate figures
    start = time.perf_counter()

    plot_risk_analysis(results)

    plotting_time = time.perf_counter() - start

    # Estimate risk thresholds
    start = time.perf_counter()

    thresholds = analyze_risk_thresholds(inputs)

    threshold_time = time.perf_counter() - start

    save_risk_results(
        thresholds,
        filename="risk_thresholds.csv"
    )

    total_time = time.perf_counter() - total_start

    # Computational performance
    print("\nComputational Performance")

    print(f"Input loading and precomputation: {loading_time:.4f} s")
    print(f"Eight risk scenarios: {simulation_time:.4f} s")
    print(f"Average time per scenario: {simulation_time / len(risk_multipliers):.4f} s")
    print(f"Figure generation: {plotting_time:.4f} s")
    print(f"Threshold estimation: {threshold_time:.4f} s")
    print(f"Total execution time: {total_time:.4f} s")


if __name__ == "__main__":
    main()