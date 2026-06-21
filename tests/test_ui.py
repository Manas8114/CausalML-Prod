import pytest
import os
import sys

def test_dag_editor_app():
    try:
        from streamlit.testing.v1 import AppTest
    except ImportError:
        pytest.skip("streamlit not installed")

    if not os.path.exists("app/main.py"):
        pytest.skip("app/main.py not found")
        
    at = AppTest.from_file("app/main.py", default_timeout=30).run()
    
    assert not at.exception
    
    # Check that main elements rendered
    assert at.title[0].value == "Causal DAG Editor"
    
    # Check text area exists and has content
    assert len(at.text_area) > 0
    assert "graph [" in at.text_area[0].value
