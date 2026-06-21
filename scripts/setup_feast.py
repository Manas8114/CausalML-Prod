import os
import pandas as pd

def setup():
    import sys
    import subprocess
    subprocess.check_call([sys.executable, "data/synthetic/generate.py", "--seed", "42", "--out", "data/synthetic/dataset_robust.csv"])
    
    # Load and convert to parquet (required by Feast FileSource)
    df = pd.read_csv("data/synthetic/dataset_robust.csv")
    df['timestamp'] = pd.to_datetime(df['timestamp'])
    # Convert types to match Feast schema
    df['Z'] = df['Z'].astype('float32')
    df['N'] = df['N'].astype('float32')
    df['T'] = df['T'].astype('int32')
    df['patient_id'] = df['patient_id'].astype('int64')
    
    parquet_path = os.path.abspath("data/synthetic/dataset_robust.parquet")
    df.to_parquet(parquet_path)
    
    # Create feature_repo directory
    os.makedirs("feature_repo", exist_ok=True)
    
    # Write feature_store.yaml
    yaml_content = f"""project: causalml_prod
registry: data/registry.db
provider: local
online_store:
    type: sqlite
    path: data/online_store.db
"""
    with open("feature_repo/feature_store.yaml", "w") as f:
        f.write(yaml_content)
        
    # Write features.py
    # Note: Feast 0.29+ syntax
    py_content = f"""from datetime import timedelta
from feast import Entity, FeatureView, Field, FileSource
from feast.types import Float32, Int64, String, Int32

patient = Entity(name="patient", join_keys=["patient_id"])

patient_source = FileSource(
    path="{parquet_path.replace(os.sep, '/')}",
    timestamp_field="timestamp",
)

patient_features_view = FeatureView(
    name="patient_covariates",
    entities=[patient],
    ttl=timedelta(days=3650),
    schema=[
        Field(name="Z", dtype=Float32),
        Field(name="N", dtype=Float32),
        Field(name="T", dtype=Int32),
    ],
    online=True,
    source=patient_source,
)
"""
    with open("feature_repo/features.py", "w") as f:
        f.write(py_content)
        
    print("Feast setup complete.")

if __name__ == "__main__":
    setup()
