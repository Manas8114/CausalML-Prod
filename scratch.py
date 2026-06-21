import sys
sys.stdout.reconfigure(encoding='utf-8')
import pandas as pd
from dowhy import CausalModel
import networkx as nx

graph_path = "tests/fixtures/mediator_dag.gml"
with open(graph_path, 'r') as f:
    graph_str = f.read()

nodes = list(nx.read_gml(graph_path).nodes)
dummy_data = pd.DataFrame(0, index=[0], columns=nodes)

model = CausalModel(
    data=dummy_data,
    treatment="T",
    outcome="Y",
    graph=graph_str
)

res = model.identify_effect(estimand_type="nonparametric-nde", proceed_when_unidentifiable=True)
print("NDE:", res.estimands)
if res.estimands.get("mediation"):
    print("Mediators:", res.get_mediator_variables())

# Let's also check frontdoor if I remove T -> Y
graph_no_ty = graph_str.replace('edge [ source "T" target "Y" ]', '')
model_fd = CausalModel(
    data=dummy_data,
    treatment="T",
    outcome="Y",
    graph=graph_no_ty
)
res_fd = model_fd.identify_effect(proceed_when_unidentifiable=True)
print("\nFD estimands:", res_fd.estimands.keys())
if res_fd.estimands.get("frontdoor"):
    print("Frontdoor vars:", res_fd.get_frontdoor_variables())

