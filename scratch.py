import pandas as pd
from dowhy import CausalModel
import networkx as nx

df = pd.DataFrame({
    'T': [0, 1] * 50,
    'Y': [1, 2] * 50,
    'Z': [0.5, 0.6] * 50
})
model = CausalModel(
    data=df,
    treatment='T',
    outcome='Y',
    common_causes=['Z']
)
identified_estimand = model.identify_effect(proceed_when_unidentifiable=True)
estimate = model.estimate_effect(identified_estimand, method_name="backdoor.linear_regression")

ref = model.refute_estimate(identified_estimand, estimate, method_name="random_common_cause", num_simulations=5)
print(ref.refutation_result)
