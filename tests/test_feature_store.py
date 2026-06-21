import pandas as pd
from datetime import datetime
from feast import FeatureStore
import os

def test_historical_features():
    # Only run if repo exists
    if not os.path.exists("feature_repo"):
        pytest.skip("Feast repo not found")
        
    store = FeatureStore(repo_path="feature_repo")
    
    entity_df = pd.DataFrame.from_dict({
        "patient_id": [0, 1, 2],
        "event_timestamp": [
            datetime(2024, 12, 31),
            datetime(2024, 12, 31),
            datetime(2024, 12, 31),
        ]
    })
    
    training_data = store.get_historical_features(
        entity_df=entity_df,
        features=[
            "patient_covariates:Z",
            "patient_covariates:N",
            "patient_covariates:T"
        ]
    ).to_df()
    
    assert len(training_data) == 3
    assert "Z" in training_data.columns
    assert "N" in training_data.columns
    assert "T" in training_data.columns
    assert not training_data["Z"].isnull().all()

def test_online_features():
    if not os.path.exists("feature_repo"):
        pytest.skip("Feast repo not found")
        
    store = FeatureStore(repo_path="feature_repo")
    
    features = store.get_online_features(
        features=[
            "patient_covariates:Z",
            "patient_covariates:N",
            "patient_covariates:T"
        ],
        entity_rows=[{"patient_id": 0}, {"patient_id": 1}]
    ).to_dict()
    
    assert "Z" in features
    assert len(features["Z"]) == 2
    assert features["Z"][0] is not None
