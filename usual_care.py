# Author: Claire Kim
# AI assistance: Code organization and output formatting.

# This file builds the usual care baseline.
# It counts how many cancers are found each year,
# at each stage, when there is no MCED screening.

from load_data import get_incidence_rate


def calculate_diagnoses(population, incidence_rate):
    """
    Expected new diagnoses in one year.

    The incidence rate is cases per 100,000 people,
    so we divide by 100,000 to get a count.
    The count can be a decimal because it is an
    expected count, not a count of real people.
    """
    return population * incidence_rate / 100000


def calculate_deaths(population, mortality_probability):
    """
    Expected background deaths in one year.

    These are deaths before a cancer diagnosis.
    Deaths after a diagnosis are handled in survival.py.
    """
    return population * mortality_probability


def update_population(population, diagnoses, deaths):
    """
    People left alive and undiagnosed at the end of the year.

    People leave this group when they are diagnosed or
    when they die. Diagnosed people may still be alive,
    they just leave the undiagnosed group.
    """
    return population - diagnoses - deaths


def simulate_usual_care(incidence, mortality, cohort_size=100000, start_age=50, max_age=100):
    """
    Run the usual care simulation, age by age.

    incidence is keyed by (cancer, age group, stage).
    mortality is keyed by age.
    Returns one result for each year.
    """
    population = float(cohort_size)
    results = []

    # Get the list of cancers from the incidence data.
    # Sort it so the order is the same every time.
    cancers = []
    for key in incidence:
        cancer = key[0]
        if cancer not in cancers:
            cancers.append(cancer)
    cancers.sort()

    for age in range(start_age, max_age):
        diagnoses = {}

        # Count diagnoses for each cancer and stage.
        for cancer in cancers:
            for stage in range(1, 5):
                rate = get_incidence_rate(incidence, cancer, age, stage)
                cases = calculate_diagnoses(population, rate)
                diagnoses[(cancer, stage)] = cases

        total_cases = sum(diagnoses.values())

        # Count background deaths from the same starting
        # population. This is a simple model. In real life,
        # diagnosis and death compete in the same year.
        deaths = calculate_deaths(population, mortality[age])
        remaining = update_population(population, total_cases, deaths)

        results.append({
            "age": age,
            "population": population,
            "diagnoses": diagnoses,
            "total_cases": total_cases,
            "deaths": deaths,
            "remaining": remaining
        })

        population = remaining

    return results


def summarize_diagnoses(results):
    """
    Add up lifetime diagnoses by stage.

    The total should be about 37,539 in the base case.
    That is about 37.5% of the 100,000 cohort.
    """
    stage_totals = {1: 0.0, 2: 0.0, 3: 0.0, 4: 0.0}

    for row in results:
        for key in row["diagnoses"]:
            stage = key[1]
            cases = row["diagnoses"][key]
            stage_totals[stage] += cases

    return stage_totals
