from causalml_prod.translation.interpreter import BusinessInterpreter

def test_business_translation_positive():
    interpreter = BusinessInterpreter(treatment_cost=10.0, outcome_revenue=50.0)
    impact = interpreter.translate(ate=0.5, ci_low=0.3, ci_high=0.7)
    
    assert impact.expected_profit_per_treatment == 15.0
    assert impact.roi_percent == 150.0
    assert "Strongly recommend" in impact.recommendation
    assert "# Business Impact Report" in impact.report_markdown

def test_business_translation_negative():
    interpreter = BusinessInterpreter(treatment_cost=30.0, outcome_revenue=50.0)
    impact = interpreter.translate(ate=0.5, ci_low=0.3, ci_high=0.7)
    
    assert impact.expected_profit_per_treatment == -5.0
    assert "Do not recommend" in impact.recommendation
