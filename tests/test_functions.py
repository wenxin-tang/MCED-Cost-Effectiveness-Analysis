# Author: AI
# Reviewer: Wenxin

import math
import pytest

from usual_care import (
    calculate_diagnoses,
    calculate_deaths,
    update_population
)

from cost import discount

from interception import (
    calculate_slip_rate,
    calculate_interception
)

from survival import survival_probability

from health import (
    calculate_pre_diagnosis_ly,
    calculate_screening_disutility
)

from cost_effectiveness import calculate_icer

from simulation import adjust_incidence


# Usual care model

def test_calculate_diagnoses():
    assert calculate_diagnoses(
        100_000, 200
    ) == pytest.approx(200)


def test_calculate_deaths():
    assert calculate_deaths(
        100_000, 0.02
    ) == pytest.approx(2000)


def test_update_population():
    assert update_population(
        100_000, 200, 2000
    ) == pytest.approx(97_800)


# Economic evaluation

def test_discount():
    assert discount(
        103, 1, 0.03
    ) == pytest.approx(100)


def test_discount_at_year_zero():
    assert discount(
        100, 0, 0.03
    ) == pytest.approx(100)


# Interception model

def test_calculate_slip_rate():
    expected = math.exp(-1)

    assert calculate_slip_rate(
        1.0, 1.0
    ) == pytest.approx(expected)


def test_slip_rate_bounds():
    for dwell_time in [0.1, 0.5, 1.0, 2.0, 10.0]:

        probability = calculate_slip_rate(dwell_time)

        assert 0 <= probability <= 1


def test_slip_rate_monotonicity():
    assert calculate_slip_rate(2.0) < calculate_slip_rate(1.0)


def test_interception_probability():
    sensitivity = {
        ("lung", 1): 0.22,
        ("lung", 2): 0.80,
        ("lung", 3): 0.91,
        ("lung", 4): 0.95
    }

    dwell_time = {
        ("lung", 1): 2.0,
        ("lung", 2): 1.0,
        ("lung", 3): 0.5,
        ("lung", 4): 0.5
    }

    for stage in range(1, 5):

        result = calculate_interception(
            "lung",
            stage,
            sensitivity,
            dwell_time
        )

        probabilities = list(result["mced"].values())
        probabilities.append(result["uc"])

        assert all(
            0 <= p <= 1 for p in probabilities
        )

        assert sum(probabilities) == pytest.approx(1.0)


# Survival model

def test_survival_at_diagnosis():
    record = {
        "lead_time": 0,
        "mean_survival": 5.0,
        "overdiagnosed": False
    }

    assert survival_probability(
        record, 0
    ) == pytest.approx(1.0)


def test_exponential_survival():
    record = {
        "lead_time": 0,
        "mean_survival": 5.0,
        "overdiagnosed": False
    }

    assert survival_probability(
        record, 5
    ) == pytest.approx(math.exp(-1))


def test_lead_time_survival():
    record = {
        "lead_time": 2,
        "mean_survival": 5.0,
        "overdiagnosed": False
    }

    assert survival_probability(record, 1) == 1.0

    assert survival_probability(record, 2) == 1.0

    assert survival_probability(
        record, 7
    ) == pytest.approx(math.exp(-1))


def test_overdiagnosis_survival():
    record = {
        "lead_time": 0,
        "mean_survival": 3.5,
        "overdiagnosed": True
    }

    assert survival_probability(record, 0) == 1.0

    assert survival_probability(record, 3) == 1.0

    assert survival_probability(record, 4) == 0.0


# Health outcomes

def test_pre_diagnosis_ly():
    population = [{
        "age": 50,
        "population": 100,
        "diagnoses": 10,
        "overdiagnosed": 5,
        "deaths": 4
    }]

    assert calculate_pre_diagnosis_ly(
        population
    ) == pytest.approx(83.0)


def test_screening_disutility():
    annual_events = [{
        "age": 50,
        "uc_fp": 100,
        "mced_fp": 20,
        "incorrect_cso": 10
    }]

    assert calculate_screening_disutility(
        annual_events
    ) == pytest.approx(3.25)


# Cost-effectiveness

def test_calculate_icer():
    result = calculate_icer(
        80_000,
        90_000,
        15.0,
        15.2
    )

    assert result["incremental_cost"] == pytest.approx(10_000)

    assert result["incremental_qaly"] == pytest.approx(0.2)

    assert result["icer"] == pytest.approx(50_000)


def test_icer_zero_incremental_qaly():
    result = calculate_icer(
        80_000,
        90_000,
        15.0,
        15.0
    )

    assert result["icer"] is None


def test_dominant_strategy():
    result = calculate_icer(
        90_000,
        80_000,
        15.0,
        15.2
    )

    assert result["incremental_cost"] < 0
    assert result["incremental_qaly"] > 0


# Baseline cancer risk

def test_adjust_incidence():
    incidence = {
        ("lung", 50, 1): 100.0,
        ("lung", 50, 2): 200.0
    }

    adjusted = adjust_incidence(incidence, 2.0)

    assert adjusted[("lung", 50, 1)] == 200.0

    assert adjusted[("lung", 50, 2)] == 400.0


def test_base_case_incidence():
    incidence = {
        ("lung", 50, 1): 100.0
    }

    assert adjust_incidence(
        incidence, 1.0
    ) == incidence


def test_original_incidence_unchanged():
    incidence = {
        ("lung", 50, 1): 100.0
    }

    adjust_incidence(incidence, 2.0)

    assert incidence[("lung", 50, 1)] == 100.0


def test_invalid_risk_multiplier():
    with pytest.raises(ValueError):

        adjust_incidence(
            {("lung", 50, 1): 100.0},
            -1.0
        )