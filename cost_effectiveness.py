# Author: Xinyi
# AI assistance: Code organization and output formatting.

def calculate_icer(
    uc_cost: float,
    mced_cost: float,
    uc_qaly: float,
    mced_qaly: float
) -> dict:
    """
    Compare MCED plus usual care with usual care alone.

    uc_cost and mced_cost are the total costs of the two strategies.
    uc_qaly and mced_qaly are their total quality-adjusted life-years (QALYs). 
    Use costs and QALYs from the same cohort for both strategies.

    Return the differences in cost and QALYs, calculated as MCED minus usual care. 
    
    ICER is the cost difference divided by the QALY difference, in currency units per QALY. 
    Read it together with the signs of both differences. 
    If the absolute QALY difference is at most 1e-12, return None for the ICER to avoid dividing by a value
    that is effectively zero.
    """
    incremental_cost = mced_cost - uc_cost
    incremental_qaly = mced_qaly - uc_qaly
    
    icer = (incremental_cost / incremental_qaly
            if abs(incremental_qaly) > 1e-12
            else None)
    
    return {"incremental_cost": incremental_cost,
            "incremental_qaly": incremental_qaly,
            "icer": icer}
