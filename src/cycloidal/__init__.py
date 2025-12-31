"""Cycloidal Drive Profile Generator

A library for generating custom cycloidal drive profiles with arbitrary
tooth number differences (Δz).
"""

from .parameters import CycloidalParameters
from .core import (
    calculate_pressure_angle,
    generate_base_profile,
    generate_disk_simple,
    generate_disk_dual,
    generate_disk,
    get_disk_stats,
    check_profile_closure,
    get_profile_bounds,
)
from .geometry import (
    rotate_profile,
    array_profile,
    combine_profiles,
    translate_profile,
    scale_profile,
    create_tooth_profile,
    find_intersection_angle,
    trim_profile_at_angle,
)

__version__ = "0.1.0"

__all__ = [
    "CycloidalParameters",
    "calculate_pressure_angle",
    "generate_base_profile",
    "generate_disk_simple",
    "generate_disk_dual",
    "generate_disk",
    "get_disk_stats",
    "check_profile_closure",
    "get_profile_bounds",
    "rotate_profile",
    "array_profile",
    "combine_profiles",
    "translate_profile",
    "scale_profile",
    "create_tooth_profile",
    "find_intersection_angle",
    "trim_profile_at_angle",
]
