from typing import Dict, Any

def calculate_runway(budget: float, monthly_burn: float) -> float:
    """Calculates operational runway in months."""
    if monthly_burn <= 0:
        return 999.0
    return round(budget / monthly_burn, 1)

def calculate_break_even(startup_cost: float, price_per_unit: float, cost_per_unit: float) -> Dict[str, Any]:
    """Calculates unit sales needed to break even.
    
    Returns a dict with 'units_needed', 'revenue_needed', and status message.
    """
    contribution_margin = price_per_unit - cost_per_unit
    if contribution_margin <= 0:
        return {
            "units_needed": float('inf'),
            "revenue_needed": float('inf'),
            "status": "Infeasible: Unit cost exceeds or equals sales price. Review pricing model."
        }
    
    units = int(startup_cost / contribution_margin)
    revenue = units * price_per_unit
    return {
        "units_needed": units,
        "revenue_needed": round(revenue, 2),
        "contribution_margin": round(contribution_margin, 2),
        "status": "Feasible"
    }

def calculate_growth_projections(base_revenue: float, annual_growth_rate: float, years: int = 3) -> list:
    """Projects annual revenues based on growth rate."""
    projections = []
    current = base_revenue
    for year in range(1, years + 1):
        current = current * (1 + annual_growth_rate)
        projections.append({
            "year": f"Year {year}",
            "revenue": round(current, 2)
        })
    return projections
