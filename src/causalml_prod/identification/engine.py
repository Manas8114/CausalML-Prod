import pandas as pd
from typing import Literal, Optional, List
from pydantic import BaseModel
from dowhy import CausalModel
import networkx as nx

class IdentificationResult(BaseModel):
    identifiable: bool
    estimand_type: Literal["backdoor", "iv", "frontdoor", "mediation", "none"]
    adjustment_set: List[str]
    blocking_reason: Optional[str] = None

class IdentificationEngine:
    def identify(self, graph_path: str, treatment: str, outcome: str, effect_type: str = "total") -> IdentificationResult:
        graph = nx.read_gml(graph_path)
        nodes = list(graph.nodes)
        
        dummy_data = pd.DataFrame(0, index=[0], columns=nodes)
        
        try:
            with open(graph_path, 'r') as f:
                graph_str = f.read()
            model = CausalModel(
                data=dummy_data,
                treatment=treatment,
                outcome=outcome,
                graph=graph_str
            )
            
            # identify_effect calculates estimands
            identified_estimand = model.identify_effect(
                proceed_when_unidentifiable=True
            )
            
            if effect_type == "total":
                if identified_estimand.estimands.get("backdoor") is not None:
                    adj_set = identified_estimand.get_backdoor_variables()
                    # DoWhy might return None or list
                    adj_set = adj_set if adj_set is not None else []
                    return IdentificationResult(
                        identifiable=True,
                        estimand_type="backdoor",
                        adjustment_set=adj_set
                    )
            elif effect_type == "direct":
                if identified_estimand.estimands.get("frontdoor") is not None:
                    adj_set = identified_estimand.get_frontdoor_variables()
                    adj_set = adj_set if adj_set is not None else []
                    return IdentificationResult(
                        identifiable=True,
                        estimand_type="frontdoor",
                        adjustment_set=adj_set
                    )
                else:
                    identified_nde = model.identify_effect(estimand_type="nonparametric-nde", proceed_when_unidentifiable=True)
                    if identified_nde.estimands.get("mediation") is not None:
                        adj_set = identified_nde.get_mediator_variables()
                        adj_set = adj_set if adj_set is not None else []
                        return IdentificationResult(
                            identifiable=True,
                            estimand_type="mediation",
                            adjustment_set=adj_set
                        )
            
            return IdentificationResult(
                identifiable=False,
                estimand_type="none",
                adjustment_set=[],
                blocking_reason="No valid adjustment set found for the requested effect."
            )
        except Exception as e:
            return IdentificationResult(
                identifiable=False,
                estimand_type="none",
                adjustment_set=[],
                blocking_reason=str(e)
            )
