import pytest
from causalml_prod.identification.engine import IdentificationEngine

def test_confounder_dag():
    engine = IdentificationEngine()
    result = engine.identify("tests/fixtures/confounder_dag.gml", "T", "Y", "total")
    assert result.identifiable is True
    assert result.estimand_type == "backdoor"
    # Adjustment set must be exactly ['Z']
    assert set(result.adjustment_set) == {"Z"}

def test_collider_dag():
    engine = IdentificationEngine()
    result = engine.identify("tests/fixtures/collider_dag.gml", "T", "Y", "total")
    # According to prompt: identifiable=False with blocking reason OR identifiable=True with C excluded
    # DoWhy correctly returns identifiable=True, adjustment_set=['Z'] (excluding C)
    assert result.identifiable is True
    assert "C" not in result.adjustment_set
    assert set(result.adjustment_set) == {"Z"}

def test_mediator_dag():
    engine = IdentificationEngine()
    
    # Total effect query
    result_total = engine.identify("tests/fixtures/mediator_dag.gml", "T", "Y", "total")
    assert result_total.identifiable is True
    assert result_total.estimand_type == "backdoor"
    assert "M" not in result_total.adjustment_set
    
    # Direct effect query
    result_direct = engine.identify("tests/fixtures/mediator_dag.gml", "T", "Y", "direct")
    assert result_direct.identifiable is True
    assert result_direct.estimand_type in ["frontdoor", "mediation"]
    assert "M" in result_direct.adjustment_set
