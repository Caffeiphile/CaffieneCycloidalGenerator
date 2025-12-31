# Cycloidal Drive Profile Generator - Technical Reference

## Overview
This document provides the mathematical framework and implementation methodology for generating custom cycloidal drive profiles with arbitrary tooth number differences (Δz).

## Fundamental Concepts

### What is a Cycloidal Drive?
A cycloidal drive is a high-reduction-ratio speed reducer that uses a cycloidal disk with lobes that mesh with pins on a housing. The profile is an **epitrochoid curve** - the path traced by a point on a circle rolling inside another circle.

### Key Terminology
- **z_P**: Number of pins on the outer housing
- **z_R**: Number of lobes on the cycloidal disk
- **Δz**: Tooth number difference = z_P - z_R (typically 1 or 2)
- **Reduction ratio**: z_R (or z_P - 1 for Δz = 1, z_P - 2 for Δz = 2)

## Design Parameters

Every cycloidal profile requires these four fundamental parameters:

1. **R_C** - Pitch circle radius (radius where pin centers lie)
2. **r_P** - Pin radius
3. **e** - Eccentricity (offset of cycloidal disk rotation)
4. **u** - Gear ratio = z_P / Δz

### Parameter Relationships
```
Number of pins: z_P = u × Δz
Number of lobes: z_R = z_P - Δz
Reduction ratio: z_R (for most configurations)
Dimensionless factor: k = u·e / R_C
```

### Typical Design Constraints
- e ≈ 0.01 to 0.02 × R_C (eccentricity typically 1-2% of pitch radius)
- k < 0.5 (dimensionless factor should be moderate)
- r_P should allow clearance but not be too small (contact stress considerations)

## Mathematical Equations

### Base Cycloidal Profile (Δz = 1 equivalent)

The base profile coordinates are generated parametrically with angle θ:

**X-coordinate:**
```
x_C = R_C·cos(θ) - e·cos(u·θ) - r_P·cos(θ - ψ)
```

**Y-coordinate:**
```
y_C = R_C·sin(θ) - e·sin(u·θ) - r_P·sin(θ - ψ)
```

**Pressure angle ψ:**
```
ψ = arctan[k·sin[(u-1)·θ] / (1 - k·cos[(u-1)·θ])]
```

Where k = u·e/R_C

### Curvature Radius

The local curvature radius at any point on the profile:

```
ρ = {R_C · [1 + k² - 2·k·cos((u-1)·θ)]^(3/2)} / {1 + u·k² - (1+i_c)·k·cos[(u-1)·θ]} - r_P
```

Note: i_c appears in the source material but is not explicitly defined. For initial implementations, use i_c = 0 or 1.

**Critical consideration**: ρ must remain positive to avoid interference/undercut conditions.

### Inflection Point

The angle where curvature changes from convex to concave:

```
θ_inf = (1/(u-1)) · arccos[(1 + u·k²) / ((1+u)·k)]
```

This point must be real (arccos argument must be ≤ 1 in absolute value).

## Profile Generation Methodology

### Algorithm for Any Δz

**Step 1: Generate Base Profile**
```
For θ from 0 to 2π with small increments (e.g., 0.001 rad):
    1. Calculate k = u·e/R_C
    2. Calculate ψ using pressure angle equation
    3. Calculate x_C and y_C
    4. Store coordinate pair (x_C, y_C)
```

**Step 2: Handle Tooth Number Difference**

**For Δz = 1:**
- Base profile IS the final profile
- One complete profile = one lobe
- Copy and rotate this profile z_R times around origin
- Rotation angles: n × (2π/z_R) for n = 0, 1, 2, ..., z_R-1

**For Δz = 2:**
- Generate base profile (call it Profile A)
- Create rotated copy (Profile B) rotated by τ_C = π/z_P
- The combination of A and B creates ONE tooth
- Copy and rotate this combined tooth z_R times around origin
- Rotation angles: n × (2π/z_R) for n = 0, 1, 2, ..., z_R-1

**For Δz > 2:**
- Generate Δz copies of the base profile
- Rotate each copy by successive multiples of τ_C = 2π/(z_P·Δz)
- Rotation angles for base profiles: m × τ_C for m = 0, 1, 2, ..., Δz-1
- This creates ONE tooth
- Copy and rotate this combined tooth z_R times around origin

**Step 3: Finding Intersection Points (for Δz ≥ 2)**

The intersection point Y_pt of adjacent base profiles occurs where:
```
arctan[y_C(θ_pt) / x_C(θ_pt)] = τ_C/2 = π/z_C
```

Where z_C = z_P for Δz = 2. Solve numerically for θ_pt.

### Rotation Transformation

To rotate a point (x, y) by angle α:
```
x_rot = x·cos(α) - y·sin(α)
y_rot = x·sin(α) + y·cos(α)
```

## Implementation Strategy

### Phase 1: Single Profile Generation
1. Implement base profile equations (1, 2, 4)
2. Validate with known examples
3. Add curvature checking (equation 5)
4. Export single lobe to DXF/CSV

### Phase 2: Multi-Lobe Array
1. Implement rotation transformation
2. Array single lobe/tooth around origin
3. Validate tooth count (should equal z_R)

### Phase 3: Multi-Profile Combination (Δz ≥ 2)
1. Generate multiple rotated base profiles
2. Find intersection points
3. Combine profiles correctly
4. Handle edge cases and trimming

### Phase 4: CAD Export and Validation
1. Export to standard CAD formats
2. Add center bore and mounting features
3. Interference checking
4. Motion simulation (optional)

## Validation Checklist

Before manufacturing, verify:
- [ ] Curvature radius ρ > 0 everywhere
- [ ] Number of lobes = z_R = z_P - Δz
- [ ] Profile is continuous (no gaps)
- [ ] No self-intersection
- [ ] Pin clearance adequate
- [ ] Reduction ratio = z_R (or as designed)

## Example Calculation

### Simple Case: Δz = 1, z_P = 41
```
Given:
- R_C = 100 mm
- e = 1.5 mm
- r_P = 5 mm
- Δz = 1

Calculate:
- z_P = 41 (chosen)
- u = z_P/Δz = 41/1 = 41
- z_R = z_P - Δz = 41 - 1 = 40
- k = u·e/R_C = 41×1.5/100 = 0.615
- Reduction ratio = 40:1

Process:
1. Generate base profile using equations with u=41
2. Array 40 times around origin
3. Rotation angles: 0°, 9°, 18°, ..., 351°
```

### Moderate Case: Δz = 2, z_P = 42
```
Given:
- R_C = 100 mm
- e = 1.5 mm
- r_P = 5 mm
- Δz = 2

Calculate:
- z_P = 42 (chosen)
- u = z_P/Δz = 42/2 = 21
- z_R = z_P - Δz = 42 - 2 = 40
- k = u·e/R_C = 21×1.5/100 = 0.315
- τ_C = π/z_P = π/42 ≈ 4.286°
- Reduction ratio = 40:1

Process:
1. Generate base profile with u=21
2. Create copy rotated by τ_C
3. Combine to form one tooth
4. Array 40 times around origin
5. Rotation angles: 0°, 9°, 18°, ..., 351°
```

## Common Pitfalls

1. **Wrong gear ratio u**: Remember u = z_P/Δz, not the reduction ratio
2. **Forgetting to use base profile**: Always calculate with Δz=1 equivalent (affects u)
3. **Incorrect rotation angles**: τ_C depends on both z_P AND Δz
4. **Undercut conditions**: Check ρ > 0 throughout profile
5. **Units consistency**: Radians vs degrees in trigonometric functions

## Code Structure Recommendations

### Suggested Functions
```
calculate_pressure_angle(theta, u, k) -> psi
generate_base_profile(R_C, e, r_P, u, num_points) -> [(x, y), ...]
rotate_profile(profile, angle) -> rotated_profile
calculate_curvature(theta, R_C, k, u, r_P) -> rho
array_profiles(profile, count) -> full_disk_profile
find_intersection_point(profile1, profile2) -> theta_pt
export_to_dxf(profile, filename)
```

### Key Data Structures
- Profile: List of (x, y) coordinate tuples
- Parameters: Dict or dataclass with R_C, e, r_P, u, z_P, delta_z, k
- ValidationResult: Contains curvature check, intersection check, closure check

## References

- Source equations from technical paper on cycloidal disk construction
- Epitrochoid curves: mathematical basis of cycloidal profiles
- Gear ratio relationships specific to cycloidal drives

## Output Formats

### Recommended Exports
1. **CSV**: Simple x,y coordinates for import
2. **DXF**: Standard CAD interchange format
3. **SVG**: For visualization and documentation
4. **JSON**: For parameter storage and sharing
5. **STEP/IGES**: For full 3D CAD integration

---

*This reference should be sufficient for implementing a complete cycloidal profile generator with custom parameters and arbitrary tooth number differences.*
