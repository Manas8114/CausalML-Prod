import time
import pandas as pd
import numpy as np
import statsmodels.api as sm
from typing import List
from econml.dml import LinearDML, CausalForestDML
from econml.dr import LinearDRLearner
from sklearn.linear_model import LinearRegression, LogisticRegression
from sklearn.ensemble import RandomForestRegressor, RandomForestClassifier
from causalml_prod.estimation.base import BaseEstimator, EstimateResult

class LinearAdjustmentEstimator(BaseEstimator):
    def fit(self, data: pd.DataFrame, treatment: str, outcome: str, adjustment_set: List[str]) -> EstimateResult:
        start_time = time.time()
        X = data[[treatment] + adjustment_set]
        X = sm.add_constant(X)
        y = data[outcome]
        model = sm.OLS(y, X).fit()
        
        pe = model.params[treatment]
        ci_low = model.conf_int(alpha=0.05).loc[treatment, 0]
        ci_high = model.conf_int(alpha=0.05).loc[treatment, 1]
        
        return EstimateResult(
            point_estimate=pe,
            ci_low=ci_low,
            ci_high=ci_high,
            method="LinearAdjustment",
            runtime_seconds=time.time() - start_time
        )

class IPWEstimator(BaseEstimator):
    def fit(self, data: pd.DataFrame, treatment: str, outcome: str, adjustment_set: List[str]) -> EstimateResult:
        start_time = time.time()
        X = data[adjustment_set]
        T = data[treatment]
        y = data[outcome]
        
        ps_model = LogisticRegression(penalty=None).fit(X, T)
        ps = ps_model.predict_proba(X)[:, 1]
        ps = np.clip(ps, 0.01, 0.99)
        
        weights = T / ps + (1 - T) / (1 - ps)
        
        X_wls = sm.add_constant(T)
        model = sm.WLS(y, X_wls, weights=weights).fit()
        
        pe = model.params[treatment]
        ci_low = model.conf_int(alpha=0.05).loc[treatment, 0]
        ci_high = model.conf_int(alpha=0.05).loc[treatment, 1]
        
        return EstimateResult(
            point_estimate=pe,
            ci_low=ci_low,
            ci_high=ci_high,
            method="IPW",
            runtime_seconds=time.time() - start_time
        )

class AIPWEstimator(BaseEstimator):
    def fit(self, data: pd.DataFrame, treatment: str, outcome: str, adjustment_set: List[str]) -> EstimateResult:
        start_time = time.time()
        est = LinearDRLearner(model_propensity=LogisticRegression(),
                              model_regression=LinearRegression())
        
        X = data[adjustment_set]
        T = data[treatment]
        y = data[outcome]
        
        est.fit(Y=y, T=T, X=None, W=X)
        pe = est.ate()
        ci_low, ci_high = est.ate_interval(alpha=0.05)
        
        return EstimateResult(
            point_estimate=pe,
            ci_low=ci_low,
            ci_high=ci_high,
            method="AIPW",
            runtime_seconds=time.time() - start_time
        )

class DMLEstimator(BaseEstimator):
    def fit(self, data: pd.DataFrame, treatment: str, outcome: str, adjustment_set: List[str]) -> EstimateResult:
        start_time = time.time()
        est = LinearDML(model_y=LinearRegression(),
                        model_t=LogisticRegression(),
                        discrete_treatment=True)
        
        X = data[adjustment_set]
        T = data[treatment]
        y = data[outcome]
        
        est.fit(Y=y, T=T, X=None, W=X)
        pe = est.ate()
        ci_low, ci_high = est.ate_interval(alpha=0.05)
        
        return EstimateResult(
            point_estimate=pe,
            ci_low=ci_low,
            ci_high=ci_high,
            method="LinearDML",
            runtime_seconds=time.time() - start_time
        )

class CausalForestEstimator(BaseEstimator):
    def fit(self, data: pd.DataFrame, treatment: str, outcome: str, adjustment_set: List[str]) -> EstimateResult:
        start_time = time.time()
        est = CausalForestDML(model_y=RandomForestRegressor(n_estimators=50),
                              model_t=RandomForestClassifier(n_estimators=50),
                              discrete_treatment=True,
                              cv=3)
        self.model = est
        
        X = data[adjustment_set]
        T = data[treatment]
        y = data[outcome]
        
        est.fit(Y=y, T=T, X=X, W=None)
        
        pe = est.ate(X)
        ci_low, ci_high = est.ate_interval(X, alpha=0.05)
        
        cate_estimates = pd.DataFrame({
            'point_estimate': est.effect(X)
        })
        
        return EstimateResult(
            point_estimate=pe,
            ci_low=ci_low,
            ci_high=ci_high,
            method="CausalForestDML",
            runtime_seconds=time.time() - start_time,
            cate_estimates=cate_estimates
        )
