# Author: AI
# Reviewer: Wenxin

import pytest
from simulation import load_inputs, run_simulation


risk_multipliers = [
    0.5, 0.75, 1.0, 1.25,
    1.5, 2.0, 2.5, 3.0
]


@pytest.fixture(scope="module")
def simulation_results():
    """Run all risk scenarios once for integration testing."""

    inputs = load_inputs()

    return {
        risk: run_simulation(inputs, risk)
        for risk in risk_multipliers
    }

def test_uc_population_conservation(simulation_results):
    """Verify population conservation under usual care."""

    for risk, result in simulation_results.items():

        rows = result["uc_results"]

        initial = result["cohort_size"]

        accounted = sum(
            sum(row["diagnoses"].values()) + row["deaths"]
            for row in rows
        ) + rows[-1]["remaining"]

        assert accounted == pytest.approx(
            initial, abs=1e-6, rel=0
        ), f"Risk = {risk}"


def test_mced_population_conservation(simulation_results):
    """Verify population conservation under MCED."""

    for risk, result in simulation_results.items():

        rows = result["mced_population"]

        initial = result["cohort_size"]

        accounted = sum(
            row["diagnoses"]
            + row["overdiagnosed"]
            + row["deaths"]
            for row in rows
        ) + rows[-1]["remaining"]

        assert accounted == pytest.approx(
            initial, abs=1e-6, rel=0
        ), f"Risk = {risk}"


def test_population_nonnegative(simulation_results):
    """Ensure population counts remain non-negative."""

    for risk, result in simulation_results.items():

        for key in ["uc_results", "mced_population"]:

            for row in result[key]:

                assert row["population"] >= 0, (
                    f"Risk = {risk}, age = {row['age']}"
                )

                assert row["remaining"] >= 0, (
                    f"Risk = {risk}, age = {row['age']}"
                )

                assert row["deaths"] >= 0


def test_population_monotonicity(simulation_results):
    """Verify the undiagnosed population never increases."""

    for result in simulation_results.values():

        for key in ["uc_results", "mced_population"]:

            rows = result[key]

            for row in rows:

                assert row["remaining"] <= row["population"] + 1e-6

            for previous, current in zip(rows, rows[1:]):

                assert current["population"] == pytest.approx(
                    previous["remaining"], abs=1e-6, rel=0
                )

def test_mced_diagnosis_stage(simulation_results):
    """Verify MCED does not shift diagnoses to later stages."""

    for result in simulation_results.values():

        for row in result["mced_results"]:

            assert 1 <= row["mced_stage"] <= 4

            assert row["mced_stage"] <= row["uc_stage"]

            assert row["cases"] >= 0


def test_mced_diagnosis_age(simulation_results):
    """Verify diagnosis timing and screening age restrictions."""

    for result in simulation_results.values():

        for row in result["mced_results"]:

            assert row["mced_age"] >= 50

            assert row["mced_age"] <= row["uc_age"]

            shifted = (
                row["mced_age"] != row["uc_age"]
                or row["mced_stage"] != row["uc_stage"]
            )

            if shifted:
                assert row["mced_age"] <= 79


def test_overdiagnosis_validity(simulation_results):
    """Verify overdiagnosed cancers are detected before death."""

    for result in simulation_results.values():

        for row in result["overdiagnosed_results"]:

            assert 50 <= row["mced_age"] <= 79

            assert row["mced_age"] < row["death_age"]

            assert 1 <= row["mced_stage"] <= 4

            assert row["cases"] >= 0

def test_cost_consistency(simulation_results):
    """Verify total costs equal the sum of cost components."""

    for result in simulation_results.values():

        for strategy in ["uc", "mced"]:

            screening = result[f"{strategy}_cost"]["total_cost"]

            workup = result[f"{strategy}_workup"]["total_cost"]

            treatment = result[f"{strategy}_treatment"]["total_cost"]

            total = result[f"{strategy}_total_cost"]

            assert total == pytest.approx(
                screening + workup + treatment
            )


def test_treatment_cost_consistency(simulation_results):
    """Verify treatment costs are consistent across summaries."""

    for result in simulation_results.values():

        for strategy in ["uc", "mced"]:

            treatment = result[f"{strategy}_treatment"]

            total = treatment["total_cost"]

            assert total == pytest.approx(
                sum(treatment["stage_costs"].values())
            )

            assert total == pytest.approx(
                sum(treatment["cancer_costs"].values())
            )

            assert 0 <= treatment["overdiagnosis_cost"] <= total


def test_cost_nonnegative(simulation_results):
    """Verify individual cost components are non-negative."""

    for result in simulation_results.values():

        for strategy in ["uc", "mced"]:

            assert result[f"{strategy}_cost"]["total_cost"] >= 0

            assert result[f"{strategy}_workup"]["total_cost"] >= 0

            assert result[f"{strategy}_treatment"]["total_cost"] >= 0

            assert result[f"{strategy}_total_cost"] >= 0


def test_health_outcome_bounds(simulation_results):
    """Verify QALYs do not exceed life years."""

    for result in simulation_results.values():

        for strategy in ["uc", "mced"]:

            ly = result[f"{strategy}_ly"]["ly_per_person"]

            qaly = result[f"{strategy}_qaly"]["qaly_per_person"]

            assert 0 <= qaly <= ly <= 50


def test_life_year_consistency(simulation_results):
    """Verify total life years equal pre- and post-diagnosis LY."""

    for result in simulation_results.values():

        for strategy in ["uc", "mced"]:

            ly = result[f"{strategy}_ly"]

            assert ly["total_ly"] == pytest.approx(
                ly["pre_diagnosis_ly"]
                + ly["post_diagnosis_ly"]
            )


def test_qaly_consistency(simulation_results):
    """Verify QALY accounting is internally consistent."""

    for result in simulation_results.values():

        for strategy in ["uc", "mced"]:

            qaly = result[f"{strategy}_qaly"]

            assert qaly["screening_qaly_loss"] >= 0

            expected = (
                qaly["pre_diagnosis_qaly"]
                + qaly["post_diagnosis_qaly"]
                - qaly["screening_qaly_loss"]
            )

            assert qaly["total_qaly"] == pytest.approx(expected)


def test_incremental_outcome_consistency(simulation_results):
    """Verify incremental costs and QALYs."""

    for result in simulation_results.values():

        cea = result["cea_results"]

        cohort_size = result["cohort_size"]

        expected_cost = (
            result["mced_total_cost"]
            - result["uc_total_cost"]
        ) / cohort_size

        expected_qaly = (
            result["mced_qaly"]["qaly_per_person"]
            - result["uc_qaly"]["qaly_per_person"]
        )

        assert cea["incremental_cost"] == pytest.approx(
            expected_cost
        )

        assert cea["incremental_qaly"] == pytest.approx(
            expected_qaly
        )


def test_icer_consistency(simulation_results):
    """Verify ICER calculations."""

    for result in simulation_results.values():

        cea = result["cea_results"]

        cost = cea["incremental_cost"]
        qaly = cea["incremental_qaly"]

        if abs(qaly) <= 1e-12:
            assert cea["icer"] is None
        else:
            assert cea["icer"] == pytest.approx(cost / qaly)
            

def test_base_case_reproducibility(simulation_results):
    """Verify the established base-case simulation results."""

    result = simulation_results[1.0]

    cea = result["cea_results"]

    assert sum(result["uc_totals"].values()) == pytest.approx(
        37538.53, abs=0.01, rel=0
    )

    assert result["stage_shifted_cases"] == pytest.approx(
        6858.41, abs=0.01, rel=0
    )

    assert result["overdiagnosed_cases"] == pytest.approx(
        274.58, abs=0.01, rel=0
    )

    assert cea["incremental_cost"] == pytest.approx(
        7202.36, abs=0.01, rel=0
    )

    assert cea["incremental_qaly"] == pytest.approx(
        0.1113, abs=0.0001, rel=0
    )

    assert cea["icer"] == pytest.approx(
        64697.67, abs=0.01, rel=0
    )

def test_cancer_diagnoses_increase_with_risk(simulation_results):
    """Check the established cancer incidence trend."""

    diagnoses = [
        sum(simulation_results[risk]["uc_totals"].values())
        for risk in risk_multipliers
    ]

    assert all(
        current > previous
        for previous, current in zip(diagnoses, diagnoses[1:])
    )


def test_incremental_cost_decreases_with_risk(simulation_results):
    """Check the established incremental cost trend."""

    costs = [
        simulation_results[risk]["cea_results"]["incremental_cost"]
        for risk in risk_multipliers
    ]

    assert all(
        current < previous
        for previous, current in zip(costs, costs[1:])
    )


def test_incremental_qaly_increases_with_risk(simulation_results):
    """Check the established incremental QALY trend."""

    qalys = [
        simulation_results[risk]["cea_results"]["incremental_qaly"]
        for risk in risk_multipliers
    ]

    assert all(
        current > previous
        for previous, current in zip(qalys, qalys[1:])
    )


def test_high_risk_dominance(simulation_results):
    """Verify dominance in the established high-risk scenarios."""

    for risk in [2.5, 3.0]:

        cea = simulation_results[risk]["cea_results"]

        assert cea["incremental_cost"] < 0

        assert cea["incremental_qaly"] > 0
