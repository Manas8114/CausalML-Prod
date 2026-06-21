import pandas as pd
from typing import List
from dowhy import CausalModel

def run_refuter_sweep(data: pd.DataFrame, graph_str: str, treatment: str, outcome: str, strength_grid: List[float] = [0.01, 0.05, 0.1, 0.2, 0.5]) -> pd.DataFrame:
    """
    Sweeps over confounder strengths to see how the estimate degrades using DoWhy's add_unobserved_common_cause.
    """
    model = CausalModel(
        data=data,
        treatment=treatment,
        outcome=outcome,
        graph=graph_str
    )
    identified_estimand = model.identify_effect(proceed_when_unidentifiable=True)
    
    estimate = model.estimate_effect(
        identified_estimand,
        method_name="backdoor.linear_regression"
    )
    
    results = []
    for strength in strength_grid:
        try:
            refute = model.refute_estimate(
                identified_estimand, 
                estimate,
                method_name="add_unobserved_common_cause",
                confounders_effect_on_treatment="binary_flip",
                confounders_effect_on_outcome="linear",
                effect_strength_on_treatment=strength,
                effect_strength_on_outcome=strength
            )
            results.append({
                "strength": strength,
                "refuted_estimate": refute.new_effect
            })
        except Exception as e:
            results.append({
                "strength": strength,
                "refuted_estimate": None,
                "error": str(e)
            })
    return pd.DataFrame(results)
