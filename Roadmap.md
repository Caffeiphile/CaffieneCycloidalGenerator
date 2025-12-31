# Cycloidal Drive Generator - Implementation Roadmap

## First Step: Project Setup

```bash
mkdir cycloidal-drive-generator
cd cycloidal-drive-generator
mkdir -p src/cycloidal tests examples output/{profiles,cad,images} config docs
touch src/cycloidal/__init__.py
python -m venv venv
source venv/bin/activate
pip install numpy matplotlib scipy pyyaml ezdxf pytest
```

## Phase 1: Core Mathematics (Start Here)

### 1.1 Parameters Module
- [ ] Create `src/cycloidal/parameters.py`
- [ ] Define `CycloidalParameters` dataclass with: R_C, e, r_P, z_P, delta_z
- [ ] Add computed properties: u, z_R, k
- [ ] Add `__post_init__` validation (k < 1.0, e > 0, etc.)
- [ ] Add `from_dict()` and `to_dict()` methods

### 1.2 Core Profile Generation
- [ ] Create `src/cycloidal/core.py`
- [ ] Implement `calculate_pressure_angle(theta, u, k)` using equation (4)
- [ ] Implement `generate_base_profile(params, num_points=1000)` using equations (1), (2)
    - Returns numpy array shape (N, 2) with x, y coordinates
    - Parametric sweep: theta from 0 to 2π
- [ ] Test with known parameters, verify closure (first point ≈ last point)

### 1.3 Basic Validation
- [ ] Create `src/cycloidal/validation.py`
- [ ] Implement `calculate_curvature(theta, params)` using equation (5)
- [ ] Implement `check_undercut(params, num_samples=100)` - returns True if any ρ ≤ 0
- [ ] Implement `validate_parameters(params)` - returns list of error messages

### 1.4 First Working Example
- [ ] Create `examples/basic_profile.py`
- [ ] Generate base profile with: R_C=100, e=1.5, r_P=5, z_P=41, delta_z=1
- [ ] Plot using matplotlib
- [ ] Verify profile looks correct (epicycloid-like curve)

## Phase 2: Geometry Transformations

### 2.1 Rotation and Array
- [ ] Create `src/cycloidal/geometry.py`
- [ ] Implement `rotate_profile(profile, angle_rad)` - 2D rotation matrix
- [ ] Implement `array_profile(profile, count)` - rotate profile `count` times by 2π/count
- [ ] Test rotation preserves profile shape

### 2.2 Complete Disk (Δz = 1)
- [ ] Update `core.py` with `generate_disk_simple(params)` for delta_z=1
- [ ] Array base profile z_R times around origin
- [ ] Verify tooth count equals z_R

### 2.3 Test and Visualize
- [ ] Create `examples/simple_disk.py`
- [ ] Generate full disk profile
- [ ] Plot with matplotlib, verify z_R lobes visible
- [ ] Check symmetry visually

## Phase 3: Multi-Profile Support (Δz ≥ 2)

### 3.1 Profile Combination
- [ ] Add `combine_profiles(profiles_list)` to `geometry.py`
- [ ] Calculate rotation angle τ_C = 2π/(z_P * delta_z)
- [ ] Generate delta_z rotated base profiles
- [ ] Concatenate profiles to form one tooth

### 3.2 Intersection Finding
- [ ] Implement `find_intersection_angle(params)` using equation (7)
- [ ] Solve: arctan(y_C/x_C) = π/z_C numerically
- [ ] Trim profiles at intersection points if needed

### 3.3 Complete Disk (Δz = 2)
- [ ] Add `generate_disk_dual(params)` to `core.py` for delta_z=2
- [ ] Generate two base profiles rotated by τ_C
- [ ] Combine into single tooth
- [ ] Array tooth z_R times

### 3.4 General Case
- [ ] Add `generate_disk(params)` - handles any delta_z
- [ ] Route to appropriate function based on delta_z value
- [ ] Test with delta_z = 1, 2, 3

### 3.5 Test Complex Profiles
- [ ] Create `examples/dual_profile.py` for delta_z=2
- [ ] Generate and plot: R_C=100, e=1.5, r_P=5, z_P=42, delta_z=2
- [ ] Verify 40 lobes (z_R = 42 - 2)

## Phase 4: Export Functions

### 4.1 Basic Exports
- [ ] Create `src/cycloidal/export.py`
- [ ] Implement `export_to_csv(profile, filename)` - simple x,y columns
- [ ] Implement `export_to_json(profile, params, filename)` - include metadata
- [ ] Test exports can be re-imported

### 4.2 CAD Formats
- [ ] Implement `export_to_dxf(profile, filename, params)` using ezdxf
    - Create polyline from profile points
    - Add layer with parameters as text
- [ ] Implement `export_to_svg(profile, filename, params)` using svgwrite
    - Scale to viewbox
    - Add parameter annotations

### 4.3 Visualization Export
- [ ] Implement `plot_profile(profile, params, filename=None)`
- [ ] Show profile with pins superimposed
- [ ] Add title with key parameters
- [ ] Save to PNG if filename provided

## Phase 5: Advanced Features

### 5.1 Parameter Optimization
- [ ] Create `src/cycloidal/optimization.py`
- [ ] Implement `suggest_parameters(reduction_ratio, size_mm)` - returns viable params
- [ ] Check multiple combinations, validate each
- [ ] Return best option by some criteria (minimize stress, etc.)

### 5.2 Batch Generation
- [ ] Create `examples/batch_generate.py`
- [ ] Load multiple designs from YAML config
- [ ] Generate all profiles
- [ ] Export to organized output directory

### 5.3 Animation
- [ ] Create `examples/animate_motion.py`
- [ ] Animate cycloidal disk rotating and pins engaging
- [ ] Use matplotlib animation
- [ ] Export to GIF or MP4

## Phase 6: CLI and Polish

### 6.1 Command Line Interface
- [ ] Create `scripts/generate_profile.py`
- [ ] Parse arguments: --R_C, --e, --r_P, --z_P, --delta_z, --output
- [ ] Support --config flag to load from YAML
- [ ] Add --validate-only flag for parameter checking

### 6.2 Configuration System
- [ ] Create `config/default_params.yaml` with standard designs
- [ ] Create `config/examples.yaml` with various applications
- [ ] Add config loading to parameters module

### 6.3 Documentation
- [ ] Write `README.md` with quick start
- [ ] Document all functions with docstrings
- [ ] Create `docs/api_reference.md`
- [ ] Add usage examples to `docs/examples.md`

### 6.4 Testing
- [ ] Write unit tests for all core functions
- [ ] Add integration tests for full disk generation
- [ ] Test edge cases (small k, large k, various delta_z)
- [ ] Achieve >80% code coverage

## Phase 7: Optional Enhancements

### 7.1 3D Model Generation
- [ ] Create `src/cycloidal/cad3d.py`
- [ ] Extrude profile to 3D disk
- [ ] Add mounting holes
- [ ] Export to STEP format

### 7.2 GUI Interface
- [ ] Create `src/cycloidal/gui.py` using tkinter or PyQt
- [ ] Parameter input form
- [ ] Live preview of profile
- [ ] Export buttons

### 7.3 Stress Analysis
- [ ] Implement basic contact stress calculations
- [ ] Estimate loading distribution on pins
- [ ] Flag high-stress designs

### 7.4 Manufacturing Support
- [ ] Add tool path generation for CNC
- [ ] Calculate clearances for assembly
- [ ] Generate 2D drawings with dimensions

## Quick Start Checklist (Minimum Viable Product)

**Goal: Generate and export a working cycloidal profile in <2 hours**

- [ ] Setup project structure (10 min)
- [ ] Implement `parameters.py` with basic dataclass (15 min)
- [ ] Implement `core.py` with pressure angle and base profile (30 min)
- [ ] Implement `geometry.py` with rotation and array (20 min)
- [ ] Create simple example that plots profile (15 min)
- [ ] Add CSV export function (10 min)
- [ ] Test with known parameters (10 min)
- [ ] Generate first usable DXF export (10 min)

**Result: Working generator for Δz=1 profiles with basic export**

## Validation Milestones

After each phase, verify:

**Phase 1:** Base profile closes (first ≈ last point), no undercut warnings
**Phase 2:** Full disk has z_R lobes, rotationally symmetric
**Phase 3:** Dual profile has smooth intersections, correct tooth count
**Phase 4:** DXF imports into CAD software correctly
**Phase 5:** Generated parameters produce valid profiles
**Phase 6:** CLI generates profiles matching example scripts

## Common Debugging Steps

If profile looks wrong:
- [ ] Verify u = z_P / delta_z (not reduction ratio)
- [ ] Check theta range is 0 to 2π
- [ ] Confirm using radians, not degrees
- [ ] Validate k < 1.0
- [ ] Plot pressure angle ψ vs theta (should be smooth)

If export fails:
- [ ] Check profile is numpy array shape (N, 2)
- [ ] Verify coordinates are finite (no NaN or inf)
- [ ] Ensure output directory exists

If validation fails:
- [ ] Reduce eccentricity e
- [ ] Increase pin radius r_P
- [ ] Check curvature at multiple points
- [ ] Plot curvature vs theta to find problem areas