import argparse
import numpy as np
import pandas as pd
import os

def generate_data(seed: int, num_samples: int = 10000, inject_unobserved: bool = False):
    np.random.seed(seed)
    
    # Constants
    # T -> Y direct effect: c = 3.0
    # T -> M -> Y indirect effect: b = 2.0, e = 0.5 (indirect = 2.0 * 0.5 = 1.0)
    # Total ATE = 3.0 + 1.0 = 4.0
    
    a, b, c, d, e_param, f, g = 1.0, 2.0, 3.0, 1.5, 0.5, 1.0, 1.0
    # If injected, we make U negatively confound the relationship to hide the true effect,
    # pushing the observed effect close to 0, which results in a low E-value (high fragility).
    h, i = (-2.0, 5.0) if inject_unobserved else (0.0, 0.0)
    
    # Confounder Z
    Z = np.random.normal(0, 1, num_samples)
    
    # Unobserved Confounder U
    U = np.random.normal(0, 1, num_samples)
    
    # Noise covariate N
    N_cov = np.random.normal(0, 1, num_samples)
    
    # Treatment T
    logit_T = a * Z + h * U
    prob_T = 1 / (1 + np.exp(-logit_T))
    T = np.random.binomial(1, prob_T)
    
    # Mediator M
    M = b * T + np.random.normal(0, 1, num_samples)
    
    # Outcome Y
    Y = c * T + d * Z + e_param * M + i * U + np.random.normal(0, 1, num_samples)
    
    # Collider C
    C = f * T + g * Y + np.random.normal(0, 1, num_samples)
    
    # Timestamp (for Feast later) - random dates in 2023
    base_time = pd.Timestamp("2023-01-01")
    timestamps = [base_time + pd.Timedelta(days=np.random.randint(0, 365)) for _ in range(num_samples)]
    
    df = pd.DataFrame({
        'patient_id': [int(i) for i in range(num_samples)],
        'Z': Z,
        'N': N_cov,
        'T': T,
        'M': M,
        'Y': Y,
        'C': C,
        'timestamp': timestamps
    })
    
    if inject_unobserved:
        # We don't return U, making it unobserved
        pass
        
    return df

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--out", type=str, required=True)
    parser.add_argument("--inject-unobserved-confounder", action="store_true")
    args = parser.parse_args()
    
    df = generate_data(args.seed, inject_unobserved=args.inject_unobserved_confounder)
    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    df.to_csv(args.out, index=False)
    print(f"Generated data to {args.out}")
