"""Geometric transformation and manipulation functions for cycloidal drives."""

import numpy as np
from typing import List, Tuple, Optional
from scipy.optimize import fsolve


def rotate_profile(profile: np.ndarray, angle: float) -> np.ndarray:
    """Rotate a profile by a given angle around the origin.

    Uses 2D rotation transformation:
    x_rot = x·cos(α) - y·sin(α)
    y_rot = x·sin(α) + y·cos(α)

    Args:
        profile: Profile coordinates array of shape (N, 2) with [x, y] coordinates
        angle: Rotation angle [radians], positive = counter-clockwise

    Returns:
        Rotated profile coordinates array of shape (N, 2)
    """
    # Create rotation matrix
    cos_a = np.cos(angle)
    sin_a = np.sin(angle)
    rotation_matrix = np.array([
        [cos_a, -sin_a],
        [sin_a, cos_a]
    ])

    # Apply rotation: transpose, rotate, transpose back
    rotated = profile @ rotation_matrix.T

    return rotated


def array_profile(profile: np.ndarray, count: int) -> List[np.ndarray]:
    """Create an array of rotated copies of a profile around the origin.

    Args:
        profile: Base profile coordinates array of shape (N, 2)
        count: Number of copies to create

    Returns:
        List of rotated profile arrays, each rotated by n × (2π/count)
        for n = 0, 1, 2, ..., count-1
    """
    profiles = []
    angle_increment = 2 * np.pi / count

    for i in range(count):
        angle = i * angle_increment
        rotated = rotate_profile(profile, angle)
        profiles.append(rotated)

    return profiles


def combine_profiles(profiles: List[np.ndarray]) -> np.ndarray:
    """Combine multiple profiles into a single coordinate array.

    Args:
        profiles: List of profile coordinate arrays

    Returns:
        Single array with all profiles concatenated
    """
    return np.vstack(profiles)


def get_profile_center_of_mass(profile: np.ndarray) -> np.ndarray:
    """Calculate center of mass (centroid) of a profile.

    Args:
        profile: Profile coordinates array of shape (N, 2)

    Returns:
        Centroid coordinates as array [x, y]
    """
    return np.mean(profile, axis=0)


def translate_profile(profile: np.ndarray, offset: np.ndarray) -> np.ndarray:
    """Translate a profile by a given offset.

    Args:
        profile: Profile coordinates array of shape (N, 2)
        offset: Translation offset as array [dx, dy]

    Returns:
        Translated profile coordinates array of shape (N, 2)
    """
    return profile + offset


def mirror_profile(profile: np.ndarray, axis: str = 'x') -> np.ndarray:
    """Mirror a profile across an axis.

    Args:
        profile: Profile coordinates array of shape (N, 2)
        axis: Axis to mirror across ('x' or 'y')

    Returns:
        Mirrored profile coordinates array of shape (N, 2)
    """
    mirrored = profile.copy()
    if axis == 'x':
        mirrored[:, 1] = -mirrored[:, 1]  # Flip y coordinates
    elif axis == 'y':
        mirrored[:, 0] = -mirrored[:, 0]  # Flip x coordinates
    else:
        raise ValueError(f"Invalid axis '{axis}', must be 'x' or 'y'")

    return mirrored


def scale_profile(profile: np.ndarray, scale_factor: float) -> np.ndarray:
    """Scale a profile uniformly by a factor.

    Args:
        profile: Profile coordinates array of shape (N, 2)
        scale_factor: Scaling factor (e.g., 2.0 doubles the size)

    Returns:
        Scaled profile coordinates array of shape (N, 2)
    """
    return profile * scale_factor


def find_intersection_angle(profile: np.ndarray, target_angle: float) -> Optional[int]:
    """Find the index where profile crosses a target angular position.

    The intersection point Y_pt of adjacent base profiles occurs where:
    arctan(y_C/x_C) = target_angle

    Args:
        profile: Profile coordinates array of shape (N, 2)
        target_angle: Target angle [radians]

    Returns:
        Index of the point closest to target angle, or None if not found
    """
    # Calculate angle for each point
    angles = np.arctan2(profile[:, 1], profile[:, 0])

    # Normalize target angle to [-π, π]
    target_angle = np.arctan2(np.sin(target_angle), np.cos(target_angle))

    # Find closest point
    angle_diff = np.abs(angles - target_angle)
    min_idx = np.argmin(angle_diff)

    # Check if it's reasonably close (within 1 degree)
    if angle_diff[min_idx] < np.deg2rad(1):
        return min_idx
    return None


def trim_profile_at_angle(profile: np.ndarray, start_angle: float, end_angle: float) -> np.ndarray:
    """Trim profile to only include points between start and end angles.

    Args:
        profile: Profile coordinates array of shape (N, 2)
        start_angle: Starting angle [radians]
        end_angle: Ending angle [radians]

    Returns:
        Trimmed profile array
    """
    # Calculate angle for each point
    angles = np.arctan2(profile[:, 1], profile[:, 0])

    # Normalize angles to [0, 2π]
    angles = np.mod(angles, 2 * np.pi)
    start_angle = np.mod(start_angle, 2 * np.pi)
    end_angle = np.mod(end_angle, 2 * np.pi)

    # Handle wrap-around case
    if start_angle <= end_angle:
        mask = (angles >= start_angle) & (angles <= end_angle)
    else:
        mask = (angles >= start_angle) | (angles <= end_angle)

    return profile[mask]


def create_tooth_profile(base_profile: np.ndarray, delta_z: int, z_P: int) -> np.ndarray:
    """Create a single tooth profile by combining rotated base profiles.

    For Δz ≥ 2, a single tooth consists of delta_z rotated base profiles.
    Rotation angle: τ_C = 2π/(z_P × delta_z)

    Args:
        base_profile: Base cycloidal profile
        delta_z: Tooth number difference
        z_P: Number of pins

    Returns:
        Combined tooth profile
    """
    if delta_z == 1:
        # For delta_z=1, one base profile = one tooth
        return base_profile

    # Calculate rotation angle between base profiles
    tau_C = 2 * np.pi / (z_P * delta_z)

    # Generate delta_z rotated base profiles
    tooth_profiles = []
    for m in range(delta_z):
        angle = m * tau_C
        rotated = rotate_profile(base_profile, angle)
        tooth_profiles.append(rotated)

    # Combine profiles
    tooth = combine_profiles(tooth_profiles)

    return tooth
