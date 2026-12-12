# Author: Diana Wang
# AI assistance: Code organization and output formatting.

import random
from collections import Counter

def apply_time_shift(
    cancer: str,
    uc_stage: int,
    mced_stage: int,
    dwell_time: dict
) -> float:
    """
    Estimate how much earlier cancer is diagnosed using exponential dwell-time distributions.
    """
    # MCED stage must be no later than usual care stage. 
    if mced_stage < 1 or mced_stage > uc_stage or uc_stage > 4: 
        raise ValueError("Invalid cancer stage transition.")
    
    # Start with zero years of earlier detection.
    time_shift = 0.0

    # Loop from the mced detected stage up to but not including the usual care detected stage. 
    for stage in range(mced_stage, uc_stage):
        # Look up the average time the cancer spends in the current stage.
        mean_dwell_time = dwell_time[(cancer, stage)]
        # Draw one random duration using that average, then add it to the total.
        time_shift += random.expovariate(1 / mean_dwell_time)
    return time_shift

def get_time_shift_distribution(
    cancer: str,
    uc_stage: int,
    mced_stage: int,
    dwell_time: dict,
    num_samples: int = 10000
) -> dict[int, float]:
    """
    Estimate the annual time-shift distribution.
    """
    # If the stage is unchanged, this model assigns a time shift of zero.
    if uc_stage == mced_stage:
        return {0: 1.0}

    # Track the nummber of trials that give each whole-year value.
    counts = Counter()

    # Generate a possible timeshift for each trial 
    for _ in range(num_samples):
        time_shift = apply_time_shift(cancer, uc_stage, mced_stage, dwell_time)
        # Keep only the whole years. For example, 1.8 years becomes 1.
        years = int(time_shift)
        # Count one more trial with this whole-year value.
        counts[years] += 1

    # Store the estimated probability for each whole year value.
    distribution = {}
    for years, count in counts.items():
        # Obtain the probability by dividing the number of trials gving a whole year value by the total number of trials.
        distribution[years] = count / num_samples

    # Return the probabilities in order from the smallest time shift to the largest.
    return dict(sorted(distribution.items()))


def build_time_shift_distributions(stage_shift: dict,dwell_time: dict) -> dict:
    """
    Precompute time-shift distributions.
    """
    distributions = {}

    # Read the cancer, usual care stage and MCED stage combination and its probability. 
    for key, probability in stage_shift.items():
        # If a cancer and its detected stage has zero probability, skip it
        if probability == 0:
            continue
            
        # Unpack the key
        cancer, uc_stage, mced_stage = key
        
        # Estimate the distribution of how much earlier diagnosis could occur for the cancer and stage combination.
        time_shift_distribution = get_time_shift_distribution(
            cancer, uc_stage, mced_stage, dwell_time
        )
        
        # Save the distribution under the original key. 
        distributions[key] = time_shift_distribution 
    return distributions

def adjust_stage(
    cancer: str,
    uc_stage: int,
    mced_stage: int,
    actual_shift: float,
    dwell_time: dict
) -> int:
    """
    Adjust cancer stage when the time shift is truncated.
    """
    # Start at the stage at which usual care would diagnose the cancer.
    stage = uc_stage

    # Keep track of how much time can the diagnosis be moved earlier. 
    remaining_time = actual_shift

    # Work backward one stage at a time, stopping at the intended MCED stage.
    while stage > mced_stage:
        # Look up the mean time spent in the previous stage.
        # For example, moving from stage IV back to stage III uses stage III's mean.
        mean = dwell_time[(cancer, stage - 1)]
        
        # Stop if there is not enough time to move back one more stage.
        if remaining_time < mean:
            break
            
        # Otherwise subtract the time used to move back one stage.
        remaining_time -= mean
        # Move back one stage 
        stage -= 1

    # Return the earliest stage reached with the available time.
    return stage

def simulate_mced(
    uc_results: list[dict],
    stage_shift: dict,
    dwell_time: dict,
    start_age: int = 50,
    mced_end_age: int = 79,
    distributions: dict | None = None
) -> list[dict]:
    """
    Redistribute usual care diagnoses by stage and time.
    """

    # Store the expected case counts for each resulting age and stage.
    results = []
    # Calculate the time-shift distributions if none were provided.
    if distributions is None:
        distributions = build_time_shift_distributions(stage_shift, dwell_time)
    
    # Go through the usual-care results one age at a time. 
    for row in uc_results:
        # Read the age at which usual care would diagnose these cases.
        uc_age = row["age"]
        # Read each cancer type, its usual-care diagnosis stage, and its case count.
        for (cancer, uc_stage), cases in row["diagnoses"].items():
            # Consider every outcome from stage 1 through the usual-care stage.
            for target_stage in range(1, uc_stage + 1):
                # Identify this cancer type and pair of diagnosis stages.
                key = (cancer, uc_stage, target_stage)
                # Get the probability of this stage outcome when MCED is added.
                probability = stage_shift[key]
                # Skip if the combination has zero probability 
                if probability == 0:
                    continue
                # Calculate how many cases are expected to be diagnosed at this target stage when MCED is added.
                shifted_cases = cases * probability
                # Look up the probabilities of each time shift for this cancer and pair of stages.
                distribution = distributions[key]

                
                for years, time_probability in distribution.items():
                    final_cases = (shifted_cases * time_probability)
                    mced_age = uc_age - years
                    mced_stage = target_stage
                    # Before the beginning of screening
                    if mced_age < start_age:
                        mced_age = start_age
                        actual_shift = uc_age - start_age
                        mced_stage = adjust_stage(cancer, uc_stage, target_stage, actual_shift,dwell_time)
                    # After the end of screening
                    elif mced_age > mced_end_age:
                        mced_age = uc_age
                        mced_stage = uc_stage
                    results.append({
                        "cancer": cancer,
                        "uc_age": uc_age,
                        "uc_stage": uc_stage,
                        "mced_age": mced_age,
                        "mced_stage": mced_stage,
                        "time_shift": uc_age - mced_age,
                        "cases": final_cases
                    })
    return results


def summarize_mced_diagnoses(results: list[dict]) -> dict:
    """
    Summarize MCED diagnoses by final cancer stage.
    """
    stage_totals = {
        1: 0.0,
        2: 0.0,
        3: 0.0,
        4: 0.0
    }
    for row in results:
        stage = row["mced_stage"]
        stage_totals[stage] += row["cases"]
    return stage_totals


def count_stage_shifted_cases(results: list[dict]) -> float:
    """
    Count cases diagnosed at an earlier cancer stage.
    """
    total = 0.0
    for row in results:
        if row["mced_stage"] < row["uc_stage"]:
            total += row["cases"]
    return total


def generate_undiagnosed_cancers(
    uc_results: list[dict],
    overdiagnosis_rate: float = 0.05
) -> list[dict]:
    """
    Generate undiagnosed cancer cases among background deaths.
    """
    results = []
    for row in uc_results:
        age = row["age"]
        deaths = row["deaths"]
        diagnoses = row["diagnoses"]
        potential_cases = deaths * overdiagnosis_rate
        total_diagnoses = sum(diagnoses.values())
        undiagnosed = {}
        if total_diagnoses == 0:
            continue
        for key, cases in diagnoses.items():
            weight = cases / total_diagnoses
            undiagnosed[key] = potential_cases * weight
        results.append({"age": age,"diagnoses": undiagnosed})
    return results


def simulate_overdiagnosis(
    uc_results: list[dict],
    stage_shift: dict,
    dwell_time: dict,
    overdiagnosis_rate: float = 0.05,
    distributions: dict | None = None
) -> list[dict]:
    """
    Estimate cancers detected by MCED before background death.
    """
    potential_cases = generate_undiagnosed_cancers(uc_results,overdiagnosis_rate)
    shifted_results = simulate_mced(potential_cases, stage_shift, dwell_time, distributions=distributions)
    results = []
    for row in shifted_results:
        death_age = row["uc_age"]
        diagnosis_age = row["mced_age"]
        # Cancer must be detected before death
        if diagnosis_age < death_age:
            row["overdiagnosed"] = True
            row["death_age"] = death_age
            results.append(row)
    return results

def track_mced_population(
    uc_results: list[dict],
    mced_results: list[dict],
    overdiagnosed_results: list[dict]
) -> list[dict]:
    """
    Track the undiagnosed cohort using the original UC exit events.
    """
    normal = Counter()
    overdiagnosed = Counter()
    removed_deaths = Counter()
    for row in mced_results:
        normal[row["mced_age"]] += row["cases"]
    for row in overdiagnosed_results:
        overdiagnosed[row["mced_age"]] += row["cases"]
        removed_deaths[row["death_age"]] += row["cases"]

    population = uc_results[0]["population"]
    results = []
    for row in uc_results:
        age = row["age"]
        deaths = row["deaths"] - removed_deaths[age]
        remaining = population - normal[age] - overdiagnosed[age] - deaths
        if remaining < -1e-8 or deaths < -1e-8:
            raise ValueError(f"Invalid population balance at age {age}")
        results.append({
            "age": age,
            "population": population,
            "diagnoses": normal[age],
            "overdiagnosed": overdiagnosed[age],
            "deaths": deaths,
            "remaining": remaining
        })
        population = remaining
    return results


def estimate_true_positives(
    mced_results: list[dict],
    overdiagnosed_results: list[dict],
    same_stage_probabilities: dict,
    start_age: int = 50,
    end_age: int = 79
) -> dict:
    """Estimate MCED true positives by age and cancer type."""

    true_positives = {}

    for row in mced_results:

        cancer = row["cancer"]
        age = row["mced_age"]
        stage = row["mced_stage"]
        cases = row["cases"]

        if not start_age <= age <= end_age:
            continue

        # Identifiable MCED detections
        if (
            stage < row["uc_stage"]
            or age < row["uc_age"]
        ):
            detected = cases

        # Estimate MCED detections without a shift
        else:
            probability = same_stage_probabilities[
                (cancer, stage)
            ]

            detected = cases * probability

        key = (age, cancer)

        true_positives[key] = (
            true_positives.get(key, 0.0) + detected
        )

    # Overdiagnosed cancers are also true positives
    for row in overdiagnosed_results:

        age = row["mced_age"]

        if not start_age <= age <= end_age:
            continue

        key = (age, row["cancer"])

        true_positives[key] = (
            true_positives.get(key, 0.0)
            + row["cases"]
        )

    return true_positives
