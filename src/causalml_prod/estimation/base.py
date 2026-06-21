from typing import Protocol, List, Optional
import pandas as pd
from pydantic import BaseModel, ConfigDict

class EstimateResult(BaseModel):
    model_config = ConfigDict(arbitrary_types_allowed=True)
    point_estimate: float
    ci_low: float
    ci_high: float
    method: str
    runtime_seconds: float
    cate_estimates: Optional[pd.DataFrame] = None

class BaseEstimator(Protocol):
    def fit(self, data: pd.DataFrame, treatment: str, outcome: str, adjustment_set: List[str]) -> EstimateResult:
        ...
