# Cycloidal Drive Generator - Project Structure

## Recommended Directory Organization

```
cycloidal-drive-generator/
│
├── Claude.md                          # This technical reference document
├── README.md                          # Project overview and quick start
├── requirements.txt                   # Python dependencies
├── pyproject.toml                     # Modern Python project config
│
├── src/
│   └── cycloidal/
│       ├── __init__.py
│       ├── core.py                    # Core profile generation
│       ├── geometry.py                # Geometric calculations (rotation, etc.)
│       ├── parameters.py              # Parameter classes and validation
│       ├── validation.py              # Profile validation (curvature, etc.)
│       └── export.py                  # Export to various formats
│
├── examples/
│   ├── simple_profile.py              # Basic Δz=1 example
│   ├── dual_profile.py                # Δz=2 example
│   ├── custom_ratio.py                # Custom parameters example
│   └── batch_generation.py            # Generate multiple designs
│
├── tests/
│   ├── __init__.py
│   ├── test_core.py                   # Test profile generation
│   ├── test_geometry.py               # Test rotations and transforms
│   ├── test_validation.py             # Test validation functions
│   └── test_parameters.py             # Test parameter calculations
│
├── output/
│   ├── profiles/                      # Generated profile coordinates
│   │   ├── csv/
│   │   └── json/
│   ├── cad/                          # CAD exports
│   │   ├── dxf/
│   │   ├── svg/
│   │   └── step/
│   └── images/                       # Visualization plots
│
├── notebooks/
│   ├── 01_basic_concepts.ipynb       # Interactive tutorial
│   ├── 02_parameter_exploration.ipynb # Parameter sensitivity analysis
│   └── 03_visualization.ipynb        # Advanced plotting
│
├── docs/
│   ├── mathematical_background.md     # Deep dive into equations
│   ├── api_reference.md              # Function documentation
│   ├── examples.md                   # Usage examples
│   └── troubleshooting.md            # Common issues and solutions
│
├── config/
│   ├── default_params.yaml           # Default design parameters
│   └── examples.yaml                 # Pre-configured example designs
│
└── scripts/
    ├── generate_profile.py           # CLI for profile generation
    ├── visualize_profile.py          # CLI for visualization
    └── validate_design.py            # CLI for design validation
```

## Detailed File Descriptions

### Core Source Files

#### `src/cycloidal/parameters.py`
```python
"""
Parameter classes and validation for cycloidal drives.

Classes:
- CycloidalParameters: Main parameter container
- DesignConstraints: Validation rules
"""
```

#### `src/cycloidal/core.py`
```python
"""
Core profile generation functions.

Functions:
- calculate_pressure_angle(theta, u, k) -> float
- generate_base_profile(params, num_points) -> np.ndarray
- generate_full_disk(params, delta_z) -> np.ndarray
"""
```

#### `src/cycloidal/geometry.py`
```python
"""
Geometric transformation and manipulation functions.

Functions:
- rotate_profile(profile, angle) -> np.ndarray
- array_profiles(profile, count, radius) -> np.ndarray
- find_intersection(profile1, profile2) -> tuple
"""
```

#### `src/cycloidal/validation.py`
```python
"""
Profile validation and quality checking.

Functions:
- check_curvature(profile, params) -> ValidationResult
- check_self_intersection(profile) -> bool
- validate_parameters(params) -> list[str]
"""
```

#### `src/cycloidal/export.py`
```python
"""
Export profiles to various CAD and data formats.

Functions:
- export_to_csv(profile, filename)
- export_to_dxf(profile, filename, params)
- export_to_svg(profile, filename, params)
- export_to_step(profile, filename, params)
"""
```

### Configuration Files

#### `config/default_params.yaml`
```yaml
# Default cycloidal drive parameters

standard_40to1:
  R_C: 100.0        # mm
  e: 1.5            # mm
  r_P: 5.0          # mm
  z_P: 41
  delta_z: 1

standard_80to1:
  R_C: 100.0
  e: 1.0
  r_P: 4.0
  z_P: 81
  delta_z: 1

dual_profile_40to1:
  R_C: 100.0
  e: 1.5
  r_P: 5.0
  z_P: 42
  delta_z: 2
```

#### `config/examples.yaml`
```yaml
# Example designs for various applications

small_servo:
  description: "Compact servo cycloidal drive"
  R_C: 30.0
  e: 0.5
  r_P: 2.0
  z_P: 31
  delta_z: 1

industrial_heavy:
  description: "Heavy-duty industrial reducer"
  R_C: 200.0
  e: 3.0
  r_P: 10.0
  z_P: 51
  delta_z: 1
```

### Example Scripts

#### `examples/simple_profile.py`
```python
"""
Generate a simple cycloidal profile with Δz = 1.

This is the most basic example showing:
- Parameter setup
- Profile generation
- Visualization
- Export to CSV and DXF
"""
```

#### `examples/dual_profile.py`
```python
"""
Generate a dual-profile cycloidal disk with Δz = 2.

Demonstrates:
- Combining two rotated base profiles
- Finding intersection points
- Proper tooth formation
"""
```

#### `scripts/generate_profile.py`
```python
"""
Command-line interface for profile generation.

Usage:
    python generate_profile.py --config config/default_params.yaml --design standard_40to1
    python generate_profile.py --R_C 100 --e 1.5 --r_P 5 --z_P 41 --delta_z 1
"""
```

### Testing Structure

#### `tests/test_core.py`
```python
"""
Unit tests for core profile generation.

Tests:
- Pressure angle calculation
- Base profile generation
- Profile closure
- Coordinate accuracy
"""
```

#### `tests/test_validation.py`
```python
"""
Tests for validation functions.

Tests:
- Curvature radius checks
- Undercut detection
- Parameter feasibility
- Self-intersection detection
"""
```

## Suggested Dependencies

### `requirements.txt`
```
numpy>=1.24.0
matplotlib>=3.7.0
scipy>=1.10.0
pyyaml>=6.0
ezdxf>=1.1.0          # DXF export
svgwrite>=1.4.0       # SVG export
pytest>=7.4.0
jupyter>=1.0.0
pandas>=2.0.0         # Optional: for data analysis
```

### `pyproject.toml`
```toml
[build-system]
requires = ["setuptools>=65.0", "wheel"]
build-backend = "setuptools.build_meta"

[project]
name = "cycloidal-drive-generator"
version = "0.1.0"
description = "Generate custom cycloidal drive profiles"
requires-python = ">=3.9"
dependencies = [
    "numpy>=1.24.0",
    "matplotlib>=3.7.0",
    "scipy>=1.10.0",
    "pyyaml>=6.0",
    "ezdxf>=1.1.0",
    "svgwrite>=1.4.0",
]

[project.optional-dependencies]
dev = ["pytest>=7.4.0", "black", "ruff"]
notebooks = ["jupyter>=1.0.0", "pandas>=2.0.0"]

[project.scripts]
cycloidal-gen = "cycloidal.cli:main"
```

## Development Workflow

### Initial Setup
```bash
# Clone or create project
mkdir cycloidal-drive-generator
cd cycloidal-drive-generator

# Create virtual environment
python -m venv venv
source venv/bin/activate  # or `venv\Scripts\activate` on Windows

# Install dependencies
pip install -r requirements.txt

# Install package in editable mode
pip install -e .
```

### Development Cycle
```bash
# Run tests
pytest tests/

# Generate a profile
python scripts/generate_profile.py --config config/examples.yaml --design small_servo

# Visualize results
python scripts/visualize_profile.py output/profiles/json/small_servo.json

# Run specific example
python examples/simple_profile.py
```

### Git Ignore Recommendations

#### `.gitignore`
```
# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
venv/
env/

# Output files (optional - may want to commit some examples)
output/profiles/
output/cad/
output/images/*.png

# IDEs
.vscode/
.idea/
*.swp

# Jupyter
.ipynb_checkpoints/

# OS
.DS_Store
Thumbs.db
```

## Usage Examples

### Quick Start
```python
from cycloidal import CycloidalParameters, generate_full_disk

# Define parameters
params = CycloidalParameters(
    R_C=100.0,
    e=1.5,
    r_P=5.0,
    z_P=41,
    delta_z=1
)

# Generate profile
profile = generate_full_disk(params)

# Export
export_to_dxf(profile, "output/cad/dxf/my_drive.dxf", params)
```

### Command Line
```bash
# Generate with custom parameters
python scripts/generate_profile.py \
    --R_C 100 \
    --e 1.5 \
    --r_P 5 \
    --z_P 41 \
    --delta_z 1 \
    --output output/cad/dxf/custom_drive.dxf

# Use preset configuration
python scripts/generate_profile.py \
    --config config/examples.yaml \
    --design industrial_heavy
```

## Documentation Structure

### `docs/mathematical_background.md`
- Detailed derivation of equations
- Theoretical basis
- Parameter relationships

### `docs/api_reference.md`
- Complete function signatures
- Parameter descriptions
- Return types and examples

### `docs/examples.md`
- Step-by-step tutorials
- Common use cases
- Troubleshooting tips

## Extensibility

The structure allows easy addition of:
- New export formats (add to `export.py`)
- Additional validation checks (add to `validation.py`)
- Optimization routines (new module `optimization.py`)
- GUI interface (new module `gui.py` or separate `gui/` directory)
- 3D model generation (new module `cad3d.py`)

---

This structure provides a clean, maintainable foundation for developing cycloidal drive profiles with room for expansion.