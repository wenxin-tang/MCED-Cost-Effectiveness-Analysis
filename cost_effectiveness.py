def calculate_icer(
    uc_cost: float,
    mced_cost: float,
    uc_qaly: float,
    mced_qaly: float
) -> dict:
    """
    Calculate incremental cost-effectiveness outcomes.
    """
    incremental_cost = mced_cost - uc_cost
    incremental_qaly = mced_qaly - uc_qaly
    icer = (incremental_cost / incremental_qaly
            if abs(incremental_qaly) > 1e-12
            else None)
    return {"incremental_cost": incremental_cost,
            "incremental_qaly": incremental_qaly,
            "icer": icer}
    