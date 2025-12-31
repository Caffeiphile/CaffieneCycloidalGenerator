"""Generate a complete cycloidal disk with Δz = 1.

This example demonstrates:
- Generating a full cycloidal disk (all lobes)
- Visualizing the complete disk profile
- Showing pins around the pitch circle
- Verifying tooth count and symmetry
"""

import sys
import os

# Add src to path so we can import cycloidal module
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

import numpy as np
import matplotlib.pyplot as plt
from cycloidal.parameters import CycloidalParameters
from cycloidal.core import generate_disk_simple, get_disk_stats
from cycloidal.validation import validate_parameters


def main():
    """Generate and visualize complete cycloidal disk."""

    print("=" * 60)
    print("Cycloidal Disk Generator - Full Disk Example (Δz = 1)")
    print("=" * 60)
    print()

    # Define parameters
    print("Setting up parameters...")
    params = CycloidalParameters(
        R_C=80.0,   # Pitch circle radius [mm]
        e=1.0,       # Eccentricity [mm]
        r_P=3.0,     # Pin radius [mm]
        z_P=31,      # Number of pins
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
    print()

    # Generate full disk
    print("Generating full cycloidal disk...")
    disk = generate_disk_simple(params, num_points=500)
    print(f"✓ Generated complete disk")
    print()

    # Get disk statistics
    print("Disk statistics:")
    stats = get_disk_stats(disk, params)
    print(f"  Total points: {stats['total_points']}")
    print(f"  Points per lobe: {stats['points_per_lobe']:.1f}")
    print(f"  Outer radius: {stats['outer_radius']:.2f} mm")
    print(f"  Inner radius: {stats['inner_radius']:.2f} mm")
    print(f"  Number of lobes: {params.z_R}")
    print()

    # Visualize
    print("Generating visualization...")
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 7))

    # Plot 1: Full disk profile only
    ax1.plot(disk[:, 0], disk[:, 1], 'b-', linewidth=0.8, label='Cycloidal Disk')
    ax1.plot(0, 0, 'k+', markersize=12, markeredgewidth=2, label='Center')
    ax1.set_aspect('equal')
    ax1.grid(True, alpha=0.3)
    ax1.set_xlabel('X [mm]')
    ax1.set_ylabel('Y [mm]')
    ax1.set_title(f'Complete Cycloidal Disk ({params.z_R} lobes)')
    ax1.legend()

    # Plot 2: Disk with pins
    ax2.plot(disk[:, 0], disk[:, 1], 'b-', linewidth=0.8, label='Cycloidal Disk')

    # Draw pitch circle
    theta_circle = np.linspace(0, 2 * np.pi, 200)
    pitch_x = params.R_C * np.cos(theta_circle)
    pitch_y = params.R_C * np.sin(theta_circle)
    ax2.plot(pitch_x, pitch_y, 'k--', linewidth=1, alpha=0.3, label='Pitch Circle')

    # Draw pins
    for i in range(params.z_P):
        angle = i * 2 * np.pi / params.z_P
        pin_center_x = params.R_C * np.cos(angle)
        pin_center_y = params.R_C * np.sin(angle)

        # Draw pin as circle
        pin_circle = plt.Circle(
            (pin_center_x, pin_center_y),
            params.r_P,
            color='red',
            fill=False,
            linewidth=1.5,
            alpha=0.6
        )
        ax2.add_patch(pin_circle)

    # Add one pin to legend
    ax2.plot([], [], 'ro', fillstyle='none', linewidth=1.5,
             label=f'{params.z_P} Pins (r={params.r_P} mm)')

    # Draw center
    ax2.plot(0, 0, 'k+', markersize=12, markeredgewidth=2, label='Center')

    ax2.set_aspect('equal')
    ax2.grid(True, alpha=0.3)
    ax2.set_xlabel('X [mm]')
    ax2.set_ylabel('Y [mm]')
    ax2.set_title('Disk with Pin Housing')
    ax2.legend(loc='upper right')

    # Add overall title
    fig.suptitle(
        f'Cycloidal Drive: z_P={params.z_P}, z_R={params.z_R}, '
        f'Δz={params.delta_z}, Reduction={params.reduction_ratio}:1, e={params.e} mm',
        fontsize=12, fontweight='bold'
    )

    plt.tight_layout()

    # Save plot
    output_dir = os.path.join(os.path.dirname(__file__), '..', 'output', 'images')
    os.makedirs(output_dir, exist_ok=True)
    output_path = os.path.join(output_dir, 'simple_disk.png')
    plt.savefig(output_path, dpi=150, bbox_inches='tight')
    print(f"✓ Saved visualization to: {output_path}")

    plt.show()

    print()
    print("=" * 60)
    print("Full disk generation complete!")
    print(f"The disk has {params.z_R} lobes meshing with {params.z_P} pins")
    print(f"Reduction ratio: {params.reduction_ratio}:1")
    print("=" * 60)


if __name__ == "__main__":
    main()
