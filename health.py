# Author: Xinyi
# AI assistance: Code organization and output formatting.

from survival import survival_probability

# Life Years
def calculate_pre_diagnosis_ly(
    population_results: list[dict],
    start_age: int = 50,
    discount_rate: float = 0.03
) -> float:
    """
    Estimate discounted life-years before a cancer diagnosis.

    Each population row gives the age, population, deaths, and diagnoses.
    Diagnoses can be a total or a dictionary of counts. 
    Subtract diagnosed and overdiagnosed cases, then subtract half a year for each death to
    approximate deaths occurring midway through the year.

    Discount each age's person-years to start_age and return their sum.
    """
    total_ly = 0.0
    
    for row in population_results:
        age = row["age"]
        population = row["population"]
        deaths = row["deaths"]
        diagnoses = row["diagnoses"]
        
        if isinstance(diagnoses, dict):
            diagnoses = sum(diagnoses.values())
        overdiagnosed = row.get("overdiagnosed", 0.0)
        person_years = (population - diagnoses - overdiagnosed - deaths / 2)
        total_ly += person_years / ((1 + discount_rate) ** (age - start_age))
        
    return total_ly


def calculate_post_diagnosis_ly(
    records: list[dict],
    start_age: int = 50,
    max_age: int = 100,
    discount_rate: float = 0.03
) -> float:
    """
    Estimate discounted life-years from diagnosis up to max_age.

    For each diagnosis record, average survival at the start and end of each year to estimate the fraction of that year lived. 
    For an overdiagnosed case, count only the part of the year before its fixed survival cutoff.

    Multiply by the case count, discount to start_age, 
    
    and return the sum across all records and years.
    """
    total_ly = 0.0
    
    for row in records:
        age = row["age"]
        cases = row["cases"]
        
        for t in range(max_age - age):
            
            if row["overdiagnosed"]:
                # Preserve the original background death age
                person_years = max(0.0,min(1.0, row["mean_survival"] - t))
                
            else:
                survival_start = survival_probability(row, t)
                survival_end = survival_probability(row, t + 1)
                person_years = (survival_start + survival_end) / 2
            total_ly += (cases * person_years/ (1 + discount_rate) ** (age - start_age + t))
            
    return total_ly


def calculate_life_years(
    population_results: list[dict],
    records: list[dict],
    cohort_size: float,
    start_age: int = 50,
    max_age: int = 100,
    discount_rate: float = 0.03
) -> dict:
    """
    Combine the discounted life-years before and after diagnosis.

    population_results supplies the age-specific population counts.
    records supplies the diagnosis groups and their survival inputs.
    max_age limits the post-diagnosis calculation, and start_age is the reference age for discounting.

    Return the two components, their total, and life-years per person,
    calculated by dividing the total by the starting cohort size.
    """
    pre_ly = calculate_pre_diagnosis_ly(
        population_results,
        start_age,
        discount_rate
    )
    
    post_ly = calculate_post_diagnosis_ly(
        records,
        start_age,
        max_age,
        discount_rate
    )
    
    total_ly = pre_ly + post_ly
    
    return {
        "pre_diagnosis_ly": pre_ly,
        "post_diagnosis_ly": post_ly,
        "total_ly": total_ly,
        "ly_per_person": total_ly / cohort_size
    }
    
    
# Quality-adjusted Life Years
def calculate_pre_diagnosis_qaly(
    population_results: list[dict],
    baseline_utility: dict,
    start_age: int = 50,
    discount_rate: float = 0.03
) -> float:
    """
    Estimate quality-adjusted life-years (QALYs) before diagnosis.

    For each population row, subtract diagnosed and overdiagnosed cases and half a year for each death.
    Multiply the remaining person-years by baseline_utility for that age to account for quality of life.

    Discount each age's QALYs to start_age and return their sum.
    """
    total_qaly = 0.0
    
    for row in population_results:
        age = row["age"]
        diagnoses = row["diagnoses"]
        
        if isinstance(diagnoses, dict):
            diagnoses = sum(diagnoses.values())
        person_years = (row["population"]- diagnoses- row.get("overdiagnosed", 0.0)- row["deaths"] / 2)
        total_qaly += (person_years* baseline_utility[age]/ (1 + discount_rate) ** (age - start_age))
        
    return total_qaly


def calculate_post_diagnosis_qaly(
    records: list[dict],
    baseline_utility: dict,
    cancer_utility: dict,
    start_age: int = 50,
    max_age: int = 100,
    utility_duration: int = 5,
    discount_rate: float = 0.03
) -> float:
    """
    Estimate QALYs from diagnosis up to max_age.

    Estimate the fraction of each year lived from survival at the start
    and end of the year. 
    For overdiagnosed cases, use the time remaining before their fixed survival cutoff instead.

    Use baseline_utility at the current age. 
    For the first utility_duration years starting at diagnosis, multiply it by cancer_utility for the record's cancer and stage. 
    Multiply by the case count and fraction of the year lived, discount to start_age, 
    
    and return the sum across all records.
    """
    total_qaly = 0.0
    
    for row in records:
        cancer = row["cancer"]
        stage = row["stage"]
        age = row["age"]
        cases = row["cases"]
        
        for t in range(max_age - age):
            
            # Expected survival during this cycle
            if row["overdiagnosed"]:
                person_years = max(0.0,min(1.0, row["mean_survival"] - t))
            else:
                person_years = (survival_probability(row, t)+ survival_probability(row, t + 1)) / 2
                
            # Age-specific baseline utility
            utility = baseline_utility[age + t]
            
            # Cancer-related utility adjustment
            if t < utility_duration:
                utility *= cancer_utility[(cancer, stage)]
            total_qaly += (cases* person_years* utility/ (1 + discount_rate) ** (age - start_age + t))
            
    return total_qaly


def calculate_screening_disutility(
    annual_events: list[dict],
    start_age: int = 50,
    fp_disutility: float = 0.05,
    fp_disutility_duration: float = 0.5,
    discount_rate: float = 0.03
) -> float:
    """
    Estimate the discounted QALY loss from screening-related workups.

    Each row supplies the age and expected counts of usual-care false positives, 
    MCED false positives, and incorrect cancer signal origins.
    Apply the same utility reduction and duration in years to each event type. 
    Discount each age's loss to start_age, 
    
    and return the total loss to be subtracted from QALYs.
    """
    total_loss = 0.0
    
    for row in annual_events:
        age = row["age"]
        events = (row["uc_fp"]+ row["mced_fp"]+ row["incorrect_cso"])
        total_loss += (events* fp_disutility* fp_disutility_duration/ (1 + discount_rate) ** (age - start_age))
        
    return total_loss


def calculate_qalys(
    population_results: list[dict],
    records: list[dict],
    baseline_utility: dict,
    cancer_utility: dict,
    annual_events: list[dict],
    cohort_size: float
) -> dict:
    """
    Combine discounted QALYs and subtract screening-related losses.

    population_results and records supply the pre- and post-diagnosis inputs. 
    baseline_utility is keyed by age, and cancer_utility by (cancer, stage). 
    annual_events supplies the counts used to estimate screening-related losses. 
    This function uses the helper defaults for discounting, age limits, and utility durations.

    Return both QALY components, the screening loss, the net total, 
    and net QALYs per person based on the starting cohort size.
    """
    pre_qaly = calculate_pre_diagnosis_qaly(population_results,baseline_utility)
    post_qaly = calculate_post_diagnosis_qaly(records,baseline_utility,cancer_utility)
    screening_loss = calculate_screening_disutility(annual_events)
    total_qaly = (pre_qaly+ post_qaly- screening_loss)
    
    return {
        "pre_diagnosis_qaly": pre_qaly,
        "post_diagnosis_qaly": post_qaly,
        "screening_qaly_loss": screening_loss,
        "total_qaly": total_qaly,
        "qaly_per_person": total_qaly / cohort_size
    }
