"""Core profile generation functions for cycloidal drives."""

import numpy as np
from typing import Tuple, List
from .parameters import CycloidalParameters
from .geometry import array_profile, combine_profiles, create_tooth_profile


def calculate_pressure_angle(theta: float, u: float, k: float) -> float:
    """Calculate pressure angle ψ at a given parametric angle.

    Uses equation (4) from technical reference:
    ψ = arctan[k·sin[(u-1)·θ] / (1 - k·cos[(u-1)·θ])]

    Args:
        theta: Parametric angle [radians]
        u: Gear ratio (z_P / delta_z)
        k: Dimensionless factor (u * e / R_C)

    Returns:
        Pressure angle ψ [radians]
    """
    numerator = k * np.sin((u - 1) * theta)
    denominator = 1 - k * np.cos((u - 1) * theta)
    return np.arctan2(numerator, denominator)


def generate_base_profile(
    params: CycloidalParameters,
    num_points: int = 1000
) -> np.ndarray:
    """Generate base cycloidal profile coordinates.

    Uses equations (1) and (2) from technical reference:
    x_C = R_C·cos(θ) - e·cos(u·θ) - r_P·cos(θ - ψ)
    y_C = R_C·sin(θ) - e·sin(u·θ) - r_P·sin(θ - ψ)

    Args:
        params: Cycloidal parameters
        num_points: Number of points to generate (default 1000)

    Returns:
        Numpy array of shape (num_points, 2) with [x, y] coordinates
    """
    # Extract parameters
    R_C = params.R_C
    e = params.e
    r_P = params.r_P
    u = params.u
    k = params.k

    # Generate parametric angles from 0 to 2π
    theta = np.linspace(0, 2 * np.pi, num_points)

    # Calculate pressure angle for each theta
    psi = calculate_pressure_angle(theta, u, k)

    # Calculate x and y coordinates using equations (1) and (2)
    x_C = R_C * np.cos(theta) - e * np.cos(u * theta) - r_P * np.cos(theta - psi)
    y_C = R_C * np.sin(theta) - e * np.sin(u * theta) - r_P * np.sin(theta - psi)

    # Combine into coordinate array
    profile = np.column_stack([x_C, y_C])

    return profile


def check_profile_closure(profile: np.ndarray, tolerance: float = 1e-3) -> Tuple[bool, float]:
    """Check if a profile closes (first point approximately equals last point).

    Args:
        profile: Profile coordinates array of shape (N, 2)
        tolerance: Maximum distance between first and last points [mm]

    Returns:
        Tuple of (is_closed, distance) where:
            is_closed: True if profile closes within tolerance
            distance: Distance between first and last points
    """
    first_point = profile[0]
    last_point = profile[-1]
    distance = np.linalg.norm(last_point - first_point)
    is_closed = distance < tolerance

    return is_closed, distance


def get_profile_bounds(profile: np.ndarray) -> Tuple[float, float, float, float]:
    """Get bounding box of profile.

    Args:
        profile: Profile coordinates array of shape (N, 2)

    Returns:
        Tuple of (x_min, x_max, y_min, y_max)
    """
    x_min = np.min(profile[:, 0])
    x_max = np.max(profile[:, 0])
    y_min = np.min(profile[:, 1])
    y_max = np.max(profile[:, 1])

    return x_min, x_max, y_min, y_max


def generate_disk_simple(params: CycloidalParameters, num_points: int = 1000) -> np.ndarray:
    """Generate complete cycloidal disk for delta_z = 1.

    For delta_z = 1, the disk is created by:
    1. Generating one base profile (one lobe)
    2. Rotating it z_R times around the origin
    3. Rotation angles: n × (2π/z_R) for n = 0, 1, 2, ..., z_R-1

    Args:
        params: Cycloidal parameters (must have delta_z = 1)
        num_points: Number of points per lobe (default 1000)

    Returns:
        Numpy array with all disk profile coordinates

    Raises:
        ValueError: If delta_z != 1
    """
    if params.delta_z != 1:
        raise ValueError(
            f"generate_disk_simple only works for delta_z=1, got delta_z={params.delta_z}. "
            f"Use generate_disk_dual for delta_z=2 or generate_disk for general case."
        )

    # Generate base profile (one lobe)
    base_profile = generate_base_profile(params, num_points)

    # Array the profile z_R times around origin
    profiles = array_profile(base_profile, params.z_R)

    # Combine all profiles into single array
    full_disk = combine_profiles(profiles)

    return full_disk


def get_disk_stats(disk_profile: np.ndarray, params: CycloidalParameters) -> dict:
    """Get statistics about a disk profile.

    Args:
        disk_profile: Complete disk profile coordinates
        params: Cycloidal parameters used to generate disk

    Returns:
        Dictionary with statistics:
            - total_points: Total number of points
            - points_per_lobe: Average points per lobe
            - bounds: (x_min, x_max, y_min, y_max)
            - outer_radius: Maximum radius from origin
            - inner_radius: Minimum radius from origin
    """
    total_points = len(disk_profile)
    points_per_lobe = total_points / params.z_R

    x_min, x_max, y_min, y_max = get_profile_bounds(disk_profile)

    # Calculate radii
    radii = np.sqrt(disk_profile[:, 0]**2 + disk_profile[:, 1]**2)
    outer_radius = np.max(radii)
    inner_radius = np.min(radii)

    return {
        'total_points': total_points,
        'points_per_lobe': points_per_lobe,
        'bounds': (x_min, x_max, y_min, y_max),
        'outer_radius': outer_radius,
        'inner_radius': inner_radius,
    }


def generate_disk_dual(params: CycloidalParameters, num_points: int = 1000) -> np.ndarray:
    """Generate complete cycloidal disk for delta_z = 2.

    For delta_z = 2, the disk is created by:
    1. Generating base profile
    2. Creating rotated copy at angle τ_C = π/z_P
    3. Combining both to form one tooth
    4. Arraying the tooth z_R times around the origin

    Args:
        params: Cycloidal parameters (must have delta_z = 2)
        num_points: Number of points per base profile (default 1000)

    Returns:
        Numpy array with all disk profile coordinates

    Raises:
        ValueError: If delta_z != 2
    """
    if params.delta_z != 2:
        raise ValueError(
            f"generate_disk_dual only works for delta_z=2, got delta_z={params.delta_z}. "
            f"Use generate_disk_simple for delta_z=1 or generate_disk for general case."
        )

    # Generate base profile
    base_profile = generate_base_profile(params, num_points)

    # Create tooth profile by combining rotated base profiles
    tooth = create_tooth_profile(base_profile, params.delta_z, params.z_P)

    # Array the tooth z_R times around origin
    teeth = array_profile(tooth, params.z_R)

    # Combine all teeth into single disk
    full_disk = combine_profiles(teeth)

    return full_disk


def generate_disk(params: CycloidalParameters, num_points: int = 1000) -> np.ndarray:
    """Generate complete cycloidal disk for any delta_z value.

    This is the general-purpose disk generation function that routes
    to the appropriate specialized function based on delta_z.

    For delta_z = 1: One base profile = one lobe
    For delta_z ≥ 2: delta_z base profiles combined = one tooth

    Args:
        params: Cycloidal parameters
        num_points: Number of points per base profile (default 1000)

    Returns:
        Numpy array with all disk profile coordinates
    """
    if params.delta_z == 1:
        return generate_disk_simple(params, num_points)
    elif params.delta_z == 2:
        return generate_disk_dual(params, num_points)
    else:
        # General case for delta_z > 2
        # Generate base profile
        base_profile = generate_base_profile(params, num_points)

        # Create tooth profile by combining rotated base profiles
        tooth = create_tooth_profile(base_profile, params.delta_z, params.z_P)

        # Array the tooth z_R times around origin
        teeth = array_profile(tooth, params.z_R)

        # Combine all teeth into single disk
        full_disk = combine_profiles(teeth)

        return full_disk
