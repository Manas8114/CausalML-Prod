from datetime import timedelta
from feast import Entity, FeatureView, Field, FileSource
from feast.types import Float32, Int64, String, Int32

patient = Entity(name="patient", join_keys=["patient_id"])

patient_source = FileSource(
    path="C:/Users/msgok/OneDrive/Desktop/Project/Hermes/CausalML-Prod/data/synthetic/dataset_robust.parquet",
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
