"""Profile validation and quality checking for cycloidal drives."""

import numpy as np
from typing import List, Tuple
from dataclasses import dataclass
from .parameters import CycloidalParameters


@dataclass
class ValidationResult:
    """Result of profile validation.

    Attributes:
        is_valid: Overall validation status
        errors: List of error messages
        warnings: List of warning messages
        min_curvature: Minimum curvature radius found [mm]
        has_undercut: True if undercut condition detected
    """
    is_valid: bool
    errors: List[str]
    warnings: List[str]
    min_curvature: float
    has_undercut: bool


def calculate_curvature(
    theta: float,
    params: CycloidalParameters,
    i_c: float = 0.0
) -> float:
    """Calculate curvature radius at a given parametric angle.

    Uses equation (5) from technical reference:
    ρ = {R_C · [1 + k² - 2·k·cos((u-1)·θ)]^(3/2)} / {1 + u·k² - (1+i_c)·k·cos[(u-1)·θ]} - r_P

    Args:
        theta: Parametric angle [radians]
        params: Cycloidal parameters
        i_c: Correction factor (default 0, can use 1 for alternative formulation)

    Returns:
        Curvature radius ρ [mm]
    """
    R_C = params.R_C
    k = params.k
    u = params.u
    r_P = params.r_P

    # Calculate terms
    inner_term = 1 + k**2 - 2 * k * np.cos((u - 1) * theta)
    numerator = R_C * inner_term**(3/2)
    denominator = 1 + u * k**2 - (1 + i_c) * k * np.cos((u - 1) * theta)

    rho = numerator / denominator - r_P

    return rho


def check_undercut(params: CycloidalParameters, num_samples: int = 100) -> Tuple[bool, float]:
    """Check if profile has undercut condition (negative curvature).

    Args:
        params: Cycloidal parameters
        num_samples: Number of angles to sample (default 100)

    Returns:
        Tuple of (has_undercut, min_curvature) where:
            has_undercut: True if any ρ ≤ 0
            min_curvature: Minimum curvature radius found
    """
    theta_samples = np.linspace(0, 2 * np.pi, num_samples)
    curvatures = np.array([calculate_curvature(t, params) for t in theta_samples])

    min_curvature = np.min(curvatures)
    has_undercut = min_curvature <= 0

    return has_undercut, min_curvature


def calculate_inflection_point(params: CycloidalParameters) -> Tuple[bool, float]:
    """Calculate inflection point angle where curvature changes.

    Uses equation (6) from technical reference:
    θ_inf = (1/(u-1)) · arccos[(1 + u·k²) / ((1+u)·k)]

    Args:
        params: Cycloidal parameters

    Returns:
        Tuple of (is_valid, theta_inf) where:
            is_valid: True if inflection point exists (arccos argument valid)
            theta_inf: Inflection angle [radians] (NaN if invalid)
    """
    u = params.u
    k = params.k

    # Calculate arccos argument
    arccos_arg = (1 + u * k**2) / ((1 + u) * k)

    # Check if argument is valid (must be in [-1, 1])
    if abs(arccos_arg) > 1.0:
        return False, np.nan

    theta_inf = (1 / (u - 1)) * np.arccos(arccos_arg)
    return True, theta_inf


def validate_parameters(params: CycloidalParameters) -> ValidationResult:
    """Comprehensive parameter validation.

    Args:
        params: Cycloidal parameters to validate

    Returns:
        ValidationResult with validation status and messages
    """
    errors = []
    warnings = []

    # Check for undercut
    has_undercut, min_curvature = check_undercut(params)
    if has_undercut:
        errors.append(
            f"Undercut detected: minimum curvature radius = {min_curvature:.4f} mm (must be > 0)"
        )
    elif min_curvature < params.r_P * 0.1:
        warnings.append(
            f"Very small curvature radius: {min_curvature:.4f} mm may cause manufacturing issues"
        )

    # Check k value
    if params.k >= 0.5:
        warnings.append(f"k = {params.k:.4f} is high (recommend < 0.5)")

    # Check eccentricity ratio
    e_ratio = params.e / params.R_C
    if e_ratio < 0.01:
        warnings.append(f"e/R_C = {e_ratio:.4f} is very small (typically 0.01-0.02)")
    elif e_ratio > 0.02:
        warnings.append(f"e/R_C = {e_ratio:.4f} is large (typically 0.01-0.02)")

    # Check inflection point
    has_inflection, theta_inf = calculate_inflection_point(params)
    if not has_inflection:
        warnings.append("No valid inflection point (may indicate extreme parameters)")

    # Check pin size relative to pitch radius
    if params.r_P > params.R_C * 0.1:
        warnings.append(
            f"Pin radius ({params.r_P:.2f} mm) is large relative to pitch radius "
            f"({params.R_C:.2f} mm)"
        )

    # Overall validity
    is_valid = len(errors) == 0

    return ValidationResult(
        is_valid=is_valid,
        errors=errors,
        warnings=warnings,
        min_curvature=min_curvature,
        has_undercut=has_undercut
    )


def check_self_intersection(profile: np.ndarray, tolerance: float = 1e-6) -> bool:
    """Check for self-intersection in profile (basic check).

    This is a simple check that looks for duplicate points.
    More sophisticated intersection detection would require
    line segment intersection algorithms.

    Args:
        profile: Profile coordinates array of shape (N, 2)
        tolerance: Minimum distance to consider points distinct

    Returns:
        True if potential self-intersection detected
    """
    # Simple check: look for points that are very close to each other
    # (excluding adjacent points which are naturally close)
    n = len(profile)
    for i in range(n):
        for j in range(i + 2, min(i + n - 1, n)):  # Skip adjacent points
            if j == n - 1 and i == 0:  # Allow closure
                continue
            dist = np.linalg.norm(profile[i] - profile[j])
            if dist < tolerance:
                return True
    return False
