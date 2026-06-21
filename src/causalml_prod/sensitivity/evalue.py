import numpy as np

def evalue_rr(rr: float) -> float:
    """
    Calculate E-value for a risk ratio (RR) (VanderWeele & Ding, 2017).
    If RR < 1, uses 1/RR.
    """
    if rr < 0:
        raise ValueError("RR must be positive")
    if rr == 1.0:
        return 1.0
    if rr < 1.0:
        rr = 1.0 / rr
    return rr + np.sqrt(rr * (rr - 1))

def evalue_continuous(ate: float, sd_y: float) -> float:
    """
    Calculate E-value for a continuous outcome (Difference in means).
    Uses the approximation d = ATE / SD(Y), RR ~ exp(0.91 * d).
    """
    if sd_y <= 0:
        raise ValueError("Standard deviation of outcome must be positive")
    d = abs(ate) / sd_y
    approx_rr = np.exp(0.91 * d)
    return evalue_rr(approx_rr)

def evalue_ci(estimate: float, ci_low: float, ci_high: float, is_rr: bool = False, sd_y: float = None) -> float:
    """
    Calculate the E-value for the confidence interval limit closest to the null.
    For a positive effect, this is the lower bound. For a negative effect, the upper bound.
    If the CI contains the null (0 for ATE, 1 for RR), E-value = 1.0.
    """
    if is_rr:
        if ci_low <= 1.0 <= ci_high:
            return 1.0
        limit = ci_low if estimate > 1.0 else ci_high
        return evalue_rr(limit)
    else:
        if ci_low <= 0.0 <= ci_high:
            return 1.0
        limit = ci_low if estimate > 0.0 else ci_high
        return evalue_continuous(limit, sd_y)
