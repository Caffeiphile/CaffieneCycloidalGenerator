"""Parameter classes and validation for cycloidal drives."""

from dataclasses import dataclass, field
from typing import Dict, Any
import math


@dataclass
class CycloidalParameters:
    """Parameters for cycloidal drive profile generation.

    Attributes:
        R_C: Pitch circle radius (radius where pin centers lie) [mm]
        e: Eccentricity (offset of cycloidal disk rotation) [mm]
        r_P: Pin radius [mm]
        z_P: Number of pins on the outer housing
        delta_z: Tooth number difference (z_P - z_R), typically 1 or 2

    Computed properties:
        u: Gear ratio = z_P / delta_z
        z_R: Number of lobes on cycloidal disk = z_P - delta_z
        k: Dimensionless factor = u * e / R_C
    """

    R_C: float  # Pitch circle radius
    e: float    # Eccentricity
    r_P: float  # Pin radius
    z_P: int    # Number of pins
    delta_z: int = 1  # Tooth number difference

    def __post_init__(self):
        """Validate parameters after initialization."""
        errors = []

        # Check positive values
        if self.R_C <= 0:
            errors.append("R_C must be positive")
        if self.e <= 0:
            errors.append("e must be positive")
        if self.r_P <= 0:
            errors.append("r_P must be positive")
        if self.z_P <= 0:
            errors.append("z_P must be positive")
        if self.delta_z <= 0:
            errors.append("delta_z must be positive")

        # Check integer constraints
        if not isinstance(self.z_P, int):
            errors.append("z_P must be an integer")
        if not isinstance(self.delta_z, int):
            errors.append("delta_z must be an integer")

        # Check valid relationship
        if self.delta_z >= self.z_P:
            errors.append(f"delta_z ({self.delta_z}) must be less than z_P ({self.z_P})")

        # Check dimensionless factor k (only error if k >= 1.0)
        if self.R_C > 0 and self.e > 0:
            k = self.k
            if k >= 1.0:
                errors.append(f"k = u*e/R_C = {k:.3f} must be < 1.0 (reduce e or increase R_C)")

        if errors:
            raise ValueError("Parameter validation failed:\n  " + "\n  ".join(errors))

    @property
    def u(self) -> float:
        """Gear ratio = z_P / delta_z"""
        return self.z_P / self.delta_z

    @property
    def z_R(self) -> int:
        """Number of lobes on cycloidal disk = z_P - delta_z"""
        return self.z_P - self.delta_z

    @property
    def k(self) -> float:
        """Dimensionless factor = u * e / R_C"""
        return self.u * self.e / self.R_C

    @property
    def reduction_ratio(self) -> int:
        """Reduction ratio (typically equals z_R)"""
        return self.z_R

    def to_dict(self) -> Dict[str, Any]:
        """Convert parameters to dictionary.

        Returns:
            Dictionary with all parameters and computed properties
        """
        return {
            "R_C": self.R_C,
            "e": self.e,
            "r_P": self.r_P,
            "z_P": self.z_P,
            "delta_z": self.delta_z,
            "u": self.u,
            "z_R": self.z_R,
            "k": self.k,
            "reduction_ratio": self.reduction_ratio,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "CycloidalParameters":
        """Create parameters from dictionary.

        Args:
            data: Dictionary with parameter values

        Returns:
            CycloidalParameters instance
        """
        # Only use the direct parameters, ignore computed properties
        return cls(
            R_C=data["R_C"],
            e=data["e"],
            r_P=data["r_P"],
            z_P=data["z_P"],
            delta_z=data.get("delta_z", 1),
        )

    def __str__(self) -> str:
        """String representation of parameters."""
        return (
            f"CycloidalParameters(\n"
            f"  R_C={self.R_C:.2f} mm, e={self.e:.2f} mm, r_P={self.r_P:.2f} mm\n"
            f"  z_P={self.z_P}, delta_z={self.delta_z}, z_R={self.z_R}\n"
            f"  u={self.u:.2f}, k={self.k:.4f}, reduction={self.reduction_ratio}:1\n"
            f")"
        )
