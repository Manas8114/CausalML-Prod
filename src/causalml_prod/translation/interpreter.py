from pydantic import BaseModel

class BusinessImpact(BaseModel):
    roi_percent: float
    expected_profit_per_treatment: float
    recommendation: str
    report_markdown: str

class BusinessInterpreter:
    def __init__(self, treatment_cost: float, outcome_revenue: float):
        self.treatment_cost = treatment_cost
        self.outcome_revenue = outcome_revenue
        
    def translate(self, ate: float, ci_low: float, ci_high: float) -> BusinessImpact:
        profit = (ate * self.outcome_revenue) - self.treatment_cost
        roi = (profit / self.treatment_cost) * 100
        
        profit_low = (ci_low * self.outcome_revenue) - self.treatment_cost
        
        if profit_low > 0:
            rec = "Strongly recommend deploying treatment."
        elif profit > 0:
            rec = "Recommend deploying treatment, but monitor variance."
        else:
            rec = "Do not recommend deploying treatment; expected ROI is negative."
            
        md = f"""# Business Impact Report
        
## Causal Estimate
- **Average Treatment Effect (ATE):** {ate:.2f}
- **95% Confidence Interval:** [{ci_low:.2f}, {ci_high:.2f}]

## Financials
- **Treatment Cost:** ${self.treatment_cost:.2f}
- **Value of Outcome (1 unit):** ${self.outcome_revenue:.2f}
- **Expected Profit per Treatment:** ${profit:.2f}
- **Expected ROI:** {roi:.1f}%

## Recommendation
**{rec}**
"""
        return BusinessImpact(
            roi_percent=roi,
            expected_profit_per_treatment=profit,
            recommendation=rec,
            report_markdown=md
        )
