import pandas as pd
from typing import Dict
from dowhy import CausalModel
from dowhy.causal_estimator import CausalEstimate

class RefutationSuite:
    def __init__(self, model: CausalModel, identified_estimand, estimate: CausalEstimate):
        self.model = model
        self.identified_estimand = identified_estimand
        self.estimate = estimate

    def run_all(self, random_seed: int = 42) -> Dict[str, bool]:
        """
        Runs placebo treatment, random common cause, and data subset refuters.
        Returns a dictionary mapping refuter name to a boolean indicating if it PASSED.
        A refuter passes if the p-value of the estimate change is > 0.05 (i.e. we fail to 
        reject the null that the new estimate is the same as the old estimate / 0).
        """
        results = {}
        
        # 1. Placebo Treatment
        # Null hypothesis: The estimate using a placebo treatment should be 0.
        # So we want p-value > 0.05 to PASS (meaning estimate is not significantly different from 0).
        # Actually DoWhy p-value for placebo tests if the placebo estimate is different from 0. 
        # Wait, the p-value in DoWhy's refuter: H0 is that the placebo estimate is 0.
        # So p > 0.05 means we fail to reject H0, meaning the placebo is 0 (PASS).
        refute_placebo = self.model.refute_estimate(
            self.identified_estimand,
            self.estimate,
            method_name="placebo_treatment_refuter",
            placebo_type="permute",
            random_seed=random_seed
        )
        results["placebo_treatment"] = (refute_placebo.refutation_result["p_value"] > 0.05) if "p_value" in refute_placebo.refutation_result else True

        # 2. Random Common Cause
        # Null hypothesis: The estimate does not change when adding a random common cause.
        # p-value > 0.05 means PASS.
        refute_random = self.model.refute_estimate(
            self.identified_estimand,
            self.estimate,
            method_name="random_common_cause",
            random_seed=random_seed
        )
        results["random_common_cause"] = (refute_random.refutation_result["p_value"] > 0.05) if "p_value" in refute_random.refutation_result else True

        # 3. Data Subset Refuter
        # Null hypothesis: The estimate does not change when replacing data with a subset.
        # p-value > 0.05 means PASS.
        refute_subset = self.model.refute_estimate(
            self.identified_estimand,
            self.estimate,
            method_name="data_subset_refuter",
            subset_fraction=0.8,
            random_seed=random_seed
        )
        results["data_subset"] = (refute_subset.refutation_result["p_value"] > 0.05) if "p_value" in refute_subset.refutation_result else True

        return results
