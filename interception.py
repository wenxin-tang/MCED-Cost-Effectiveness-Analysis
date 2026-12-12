# Author: Diana Wang
# AI assistance: Code organization and output formatting, and revise comments for clarity and grammar

import math

def calculate_slip_rate(dwell: float, screening_interval: float = 1.0) -> float:
    """
    Calculate the probability of missing a screening opportunity.
    """
    # Both time inputs must be positive.
    if dwell <= 0 or screening_interval <= 0:
        raise ValueError("Dwell time and screening interval must be positive.")

    # The expression in parentheses gives the probability that a screen occurs while the cancer is still in this stage. 
    # Subtract from 1 to get the probability of missing that opportunity.
    return 1 - (dwell / screening_interval * (1 - math.exp(-screening_interval / dwell)))


def calculate_interception(
    cancer: str,
    clinical_stage: int,
    sensitivity: dict,
    dwell_time: dict,
    screening_interval: float = 1.0
) -> dict:
    """Calculate MCED interception probabilities by stage."""
    
    # Store the probability that MCED detects the cancer at each stage.
    detected = {}

    # Track the fraction that could produce a signal but missed a screening opportunity.
    missed = 0.0
    
    # Start at zero because there is no previous modeled stage before stage I.
    previous_sensitivity = 0.0

    # Consider stage I through the usual-care diagnosis stage, inclusive.
    for stage in range(1, clinical_stage + 1):
        
        # Look up test sensitivity for this cancer at the current stage.
        current_sensitivity = sensitivity[(cancer, stage)]

        # Treat the increase in sensitivity as the fraction that becomes detectable for the first time at this stage.
        newly_detectable = (
            current_sensitivity - previous_sensitivity
        )

        # Add the newly detectable fraction to the detectable fraction carried forward from the previous stage.
        available = newly_detectable + missed

        # Look up the average time spent in this stage.
        dwell = dwell_time[(cancer, stage)]

        # At the usual-care diagnosis stage, assume MCED has only half
        # the mean dwell time to detect the cancer before usual care does.
        if stage == clinical_stage:
            dwell *= 0.5

        # Calculate the probability of missing the screening opportunity at this stage.
        slip = calculate_slip_rate(
            dwell,
            screening_interval
        )

        # Count the fraction that have a screening opportunity in the stage 
        # out of the cancers available for detection
        detected[stage] = available * (1 - slip)

        # Carry forward the detectable fraction that missed screening in this stage.
        missed = available * slip

        # Save this stage's sensitivity for the next stage's comparison.
        previous_sensitivity = current_sensitivity

    # Usual care diagnoses two groups: cancers that never became detectable
    # by MCED and detectable cancers that missed their screening opportunities.
    clinical = 1 - previous_sensitivity + missed

    # Return the probabilities for each detection route.
    return {
        "mced": detected, # MCED detection probabilities by stage.
        "uc": clinical # Usual-care diagnosis at the clinical stage.
    }
    
    
def build_same_stage_probabilities(
    sensitivity: dict, # Test sensitivity for each (cancer, stage).
    dwell_time: dict,  # Mean dwell time for each (cancer, stage).
    adherence: float = 0.90 # Fraction assumed to participate in screening.
) -> dict:
    """Estimate conditional MCED detection probabilities
    among cases without a stage shift."""

    # Store one probability for each (cancer, usual-care diagnosis stage).
    probabilities = {}

    # Extract the unique cancer types from the sensitivity keys and sort them.
    cancers = sorted({
        cancer for cancer, stage in sensitivity
    })

    # Repeat the calculation for each cancer.
    for cancer in cancers:
        # Try each possible usual-care diagnosis stage, from I through IV.
        for clinical_stage in range(1, 5):

            # Calculate detection probabilities using the default annual interval.
            result = calculate_interception(
                cancer,
                clinical_stage,
                sensitivity,
                dwell_time
            )

            # Keep the MCED detection probabilities by stage.
            detected = result["mced"]

            # Add the probabilities of MCED detecting the cancer before
            # the stage at which usual care would diagnose it
            earlier_stage = 0.0
            for stage, probability in detected.items():
                if stage < clinial_stage:
                    earlier_stage += probability 

            # Get the probability of MCED detecting the cancer at the same
            # stage at which usual care would diagnose it.
            same_stage = detected[clinical_stage]

            # Remove the fraction shifted to an earlier stage after accounting
            # for adherence. The remainder includes both detection methods.
            unchanged = 1 - adherence * earlier_stage
            
            key = (cancer, clinical_stage)

            if unchanged > 0:
                # Among cases diagnosed at the same stage, estimate the fraction detected by MCED.
                probabilities[key] = (adherence * same_stage) / unchanged
            else:
                # If there are no unchanged cases, store 0.0 and avoid dividing by zero.
                probabilities[key] = 0.0
                
    return probabilities
