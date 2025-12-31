"""Generate a cycloidal disk with Δz = 2 (dual profile) - FIXED VERSION.

This example demonstrates:
- Generating a cycloidal disk with delta_z = 2
- Combining two rotated base profiles to form one tooth
- Visualizing with proper eccentric offset to avoid pin collision
- Clear visualization of overlapping base profiles
"""

import sys
import os

# Add src to path so we can import cycloidal module
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

import numpy as np
import matplotlib.pyplot as plt
from cycloidal.parameters import CycloidalParameters
from cycloidal.core import generate_disk, generate_base_profile, get_disk_stats
from cycloidal.geometry import create_tooth_profile, rotate_profile
from cycloidal.validation import validate_parameters


def main():
    """Generate and visualize dual-profile cycloidal disk."""

    print("=" * 60)
    print("Cycloidal Disk Generator - Dual Profile FIXED (Δz = 2)")
    print("=" * 60)
    print()

    # Define parameters for delta_z = 2
    print("Setting up parameters...")
    params = CycloidalParameters(
        R_C=40.0,   # Pitch circle radius [mm]
        e=1,       # Eccentricity [mm] (smaller for delta_z=2)
        r_P=3.0,     # Pin radius [mm]
        z_P=22,      # Number of pins
        delta_z=2    # Tooth number difference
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
    print("Generating dual-profile cycloidal disk...")
    disk = generate_disk(params, num_points=500)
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
    print(f"  Tooth number difference: {params.delta_z}")
    print()

    # Generate single tooth for visualization
    print("Generating single tooth profile...")
    base_profile = generate_base_profile(params, num_points=500)
    tooth = create_tooth_profile(base_profile, params.delta_z, params.z_P)
    print(f"✓ Single tooth has {len(tooth)} points")
    print()

    # Visualize
    print("Generating visualization...")
    fig = plt.figure(figsize=(18, 6))
    gs = fig.add_gridspec(1, 3, hspace=0.3, wspace=0.3)
    ax1 = fig.add_subplot(gs[0, 0])
    ax2 = fig.add_subplot(gs[0, 1])
    ax3 = fig.add_subplot(gs[0, 2])

    # Calculate rotation angle for second profile
    tau_C = 2 * np.pi / (params.z_P * params.delta_z)
    rotated_base = rotate_profile(base_profile, tau_C)

    # Plot 1: Single tooth showing dual profile combination (FIXED - draw dashed lines on top)
    # Draw base profiles AFTER combined tooth with thicker lines
    ax1.plot(tooth[:, 0], tooth[:, 1], 'b-', linewidth=2, label='Combined Tooth', zorder=1)
    ax1.plot(base_profile[:, 0], base_profile[:, 1], 'g--', linewidth=2.5, alpha=0.8,
             label='Base Profile 1', zorder=2)
    ax1.plot(rotated_base[:, 0], rotated_base[:, 1], 'r--', linewidth=2.5, alpha=0.8,
             label='Base Profile 2', zorder=3)

    ax1.plot(0, 0, 'k+', markersize=10, markeredgewidth=2)
    ax1.set_aspect('equal')
    ax1.grid(True, alpha=0.3)
    ax1.set_xlabel('X [mm]')
    ax1.set_ylabel('Y [mm]')
    ax1.set_title(f'Single Tooth (Δz={params.delta_z})\nShowing 2 Base Profiles')
    ax1.legend(fontsize=9)

    # Plot 2: Full disk profile
    ax2.plot(disk[:, 0], disk[:, 1], 'b-', linewidth=0.8, label='Cycloidal Disk')
    ax2.plot(0, 0, 'k+', markersize=12, markeredgewidth=2, label='Disk Center')
    ax2.set_aspect('equal')
    ax2.grid(True, alpha=0.3)
    ax2.set_xlabel('X [mm]')
    ax2.set_ylabel('Y [mm]')
    ax2.set_title(f'Complete Disk ({params.z_R} lobes)')
    ax2.legend()

    # Plot 3: Single tooth with pins - FIXED with eccentric offset
    # Offset the single tooth by eccentricity to show proper meshing
    eccentric_offset = np.array([params.e, 0])  # Offset in x-direction
    tooth_offset = tooth + eccentric_offset

    ax3.plot(tooth_offset[:, 0], tooth_offset[:, 1], 'b-', linewidth=1.5, label='Single Tooth (offset)')

    # Draw pitch circle centered at origin (where pins are)
    theta_circle = np.linspace(0, 2 * np.pi, 200)
    pitch_x = params.R_C * np.cos(theta_circle)
    pitch_y = params.R_C * np.sin(theta_circle)
    ax3.plot(pitch_x, pitch_y, 'k--', linewidth=1, alpha=0.3, label='Pitch Circle')

    # Draw pins at origin (fixed housing)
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
            alpha=0.7
        )
        ax3.add_patch(pin_circle)

    # Mark centers
    ax3.plot(0, 0, 'r+', markersize=12, markeredgewidth=2, label='Pin Housing Center')
    ax3.plot(eccentric_offset[0], eccentric_offset[1], 'b+', markersize=12,
             markeredgewidth=2, label=f'Tooth Center (offset by e={params.e}mm)')

    # Add one pin to legend
    ax3.plot([], [], 'ro', fillstyle='none', linewidth=1.5,
             label=f'{params.z_P} Pins (r={params.r_P} mm)')

    ax3.set_aspect('equal')
    ax3.grid(True, alpha=0.3)
    ax3.set_xlabel('X [mm]')
    ax3.set_ylabel('Y [mm]')
    ax3.set_title('Single Tooth with Pin Housing\n(Tooth offset by eccentricity)')
    ax3.legend(loc='upper right', fontsize=8)

    # Add overall title
    fig.suptitle(
        f'Dual-Profile Cycloidal Drive: z_P={params.z_P}, z_R={params.z_R}, '
        f'Δz={params.delta_z}, Reduction={params.reduction_ratio}:1, e={params.e} mm',
        fontsize=12, fontweight='bold'
    )

    plt.tight_layout()

    # Save plot
    output_dir = os.path.join(os.path.dirname(__file__), '..', 'output', 'images')
    os.makedirs(output_dir, exist_ok=True)
    output_path = os.path.join(output_dir, 'dual_profile_fixed.png')
    plt.savefig(output_path, dpi=150, bbox_inches='tight')
    print(f"✓ Saved visualization to: {output_path}")

    plt.show()

    print()
    print("=" * 60)
    print("Dual-profile disk generation complete!")
    print(f"The disk has {params.z_R} lobes meshing with {params.z_P} pins")
    print(f"Each tooth is formed by {params.delta_z} overlapping base profiles")
    print(f"Disk center is offset by e={params.e} mm for proper meshing")
    print(f"Reduction ratio: {params.reduction_ratio}:1")
    print("=" * 60)


if __name__ == "__main__":
    main()
