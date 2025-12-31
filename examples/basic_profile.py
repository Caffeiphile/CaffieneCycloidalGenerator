"""Generate a simple cycloidal profile with Δz = 1.

This is the most basic example showing:
- Parameter setup
- Profile generation
- Validation
- Visualization
"""

import sys
import os

# Add src to path so we can import cycloidal module
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

import numpy as np
import matplotlib.pyplot as plt
from cycloidal.parameters import CycloidalParameters
from cycloidal.core import generate_base_profile, check_profile_closure
from cycloidal.validation import validate_parameters


def main():
    """Generate and visualize basic cycloidal profile."""

    print("=" * 60)
    print("Cycloidal Profile Generator - Basic Example")
    print("=" * 60)
    print()

    # Define parameters (adjusted to avoid undercut)
    print("Setting up parameters...")
    params = CycloidalParameters(
        R_C=100.0,   # Pitch circle radius [mm]
        e=1,       # Eccentricity [mm]
        r_P=3.0,     # Pin radius [mm]
        z_P=30,      # Number of pins
        delta_z=1    # Tooth number difference
    )

    print(params)
    print()

    # Validate parameters
    print("Validating parameters...")
    validation = validate_parameters(params)

    if validation.errors:
        print("ERRORS:")
        for error in validation.errors:
            print(f"  ✗ {error}")
        print("\nCannot generate profile due to errors.")
        return

    if validation.warnings:
        print("WARNINGS:")
        for warning in validation.warnings:
            print(f"  ⚠ {warning}")
        print()

    print(f"✓ Parameters valid")
    print(f"  Min curvature radius: {validation.min_curvature:.4f} mm")
    print(f"  Has undercut: {validation.has_undercut}")
    print()

    # Generate base profile
    print("Generating base profile...")
    profile = generate_base_profile(params, num_points=1000)
    print(f"✓ Generated {len(profile)} points")
    print()

    # Check closure
    print("Checking profile closure...")
    is_closed, distance = check_profile_closure(profile)
    print(f"  Profile closes: {is_closed}")
    print(f"  Closure distance: {distance:.6f} mm")
    print()

    # Visualize
    print("Generating visualization...")
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))

    # Plot 1: Profile only
    ax1.plot(profile[:, 0], profile[:, 1], 'b-', linewidth=1.5, label='Cycloidal Profile')
    ax1.plot(profile[0, 0], profile[0, 1], 'go', markersize=8, label='Start Point')
    ax1.plot(profile[-1, 0], profile[-1, 1], 'ro', markersize=8, label='End Point')
    ax1.set_aspect('equal')
    ax1.grid(True, alpha=0.3)
    ax1.set_xlabel('X [mm]')
    ax1.set_ylabel('Y [mm]')
    ax1.set_title('Base Cycloidal Profile')
    ax1.legend()

    # Plot 2: Profile with pitch circle
    ax2.plot(profile[:, 0], profile[:, 1], 'b-', linewidth=1.5, label='Profile')

    # Draw pitch circle
    theta_circle = np.linspace(0, 2 * np.pi, 100)
    pitch_x = params.R_C * np.cos(theta_circle)
    pitch_y = params.R_C * np.sin(theta_circle)
    ax2.plot(pitch_x, pitch_y, 'k--', linewidth=1, alpha=0.5, label='Pitch Circle')

    # Draw center
    ax2.plot(0, 0, 'k+', markersize=12, markeredgewidth=2, label='Center')

    ax2.set_aspect('equal')
    ax2.grid(True, alpha=0.3)
    ax2.set_xlabel('X [mm]')
    ax2.set_ylabel('Y [mm]')
    ax2.set_title('Profile with Pitch Circle')
    ax2.legend()

    # Add overall title with parameters
    fig.suptitle(
        f'Cycloidal Profile: z_P={params.z_P}, z_R={params.z_R}, '
        f'Δz={params.delta_z}, Reduction={params.reduction_ratio}:1',
        fontsize=12, fontweight='bold'
    )

    plt.tight_layout()

    # Save plot
    output_dir = os.path.join(os.path.dirname(__file__), '..', 'output', 'images')
    os.makedirs(output_dir, exist_ok=True)
    output_path = os.path.join(output_dir, 'basic_profile.png')
    plt.savefig(output_path, dpi=150, bbox_inches='tight')
    print(f"✓ Saved visualization to: {output_path}")

    plt.show()

    print()
    print("=" * 60)
    print("Profile generation complete!")
    print("=" * 60)


if __name__ == "__main__":
    main()
