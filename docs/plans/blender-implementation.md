# OCFlyer Family Blender Implementation Plan (Phase 1: Lite Bare)

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a 5-tool aerospace extension to the BlenderForge plugin, then use those tools to model the OCFlyer-Lite Bare outer mold line as the parametric base for the whole OC Family (OCRacer + OCRotator follow as Phase 2/3 specs).

**Architecture:** New `BlenderForge/tools/aerospace.py` module with 5 tools (motor_pod / airfoil_naca / wing_rib_stack / tube_frame / mass_readout). All follow the existing `BlenderForgeTool` class pattern. A separate `aerospace_smoke.py` harness runs Level 2 execution tests on demand (NOT auto-run via `discover_tools` â€” that would pollute every Blender startup). Modeling work happens in a single `OCFlyer-Family.blend` file with collection-per-vehicle layout and linked-data sharing for reused components.

**Tech Stack:** Python 3.11 (Blender 5.0's embedded interpreter), `bpy`, `bmesh`, `mathutils`. BlenderForge plugin at `<blender-addons>/BlenderForge/`. HTTP API on `localhost:8400`. BlenderForge tool authoring pattern documented at `BlenderForge/tools/modeling.py:57-149`. Source spec: [`docs/specs/blender-design.md`](../specs/2026-05-20-ocflyer-family-blender-design.md).

---

## File Structure

| File | Status | Responsibility |
|---|---|---|
| `<blender-addons>/BlenderForge/tools/aerospace.py` | Create | 5 tool classes + `register_tools(registry)` |
| `<blender-addons>/BlenderForge/tools/aerospace_smoke.py` | Create | Level 2 execution smoke tests (manual-invoke) |
| `<blender-addons>/BlenderForge/core/tool_registry.py` | Modify | Add `"aerospace"` to `tool_modules` list at line 290-322 |
| `blender/OCFlyer-Family.blend` | Create | Phase 1 modeling artifact (incremental build over Chunks 1-5) |
| `blender/snapshots/` | Create | Per-chunk verification screenshots |

**No tests/ directory** â€” BlenderForge has none. Level 1 metadata self-tests run automatically via `tool_registry.discover_tools()` (line 338). Level 2 execution tests live in the `aerospace_smoke.py` harness and run on demand.

---

## Task 0: Prerequisites

**Files:** none (verification only)

- [ ] **Step 0.1: Verify Blender 5.0 + BlenderForge addon are installed and reachable**

Run in PowerShell:
```powershell
ls "<blender-addons>/BlenderForge/__init__.py"
```
Expected: file exists.

- [ ] **Step 0.2: Verify the spec doc is committed and readable**

Run in PowerShell:
```powershell
ls "(workspace-root)/docs/specs/blender-design.md"
git -C "(workspace-root)" log -1 --pretty=oneline -- docs/specs/blender-design.md
```
Expected: file exists; commit `4f04618` (or later) shown.

- [ ] **Step 0.3: Verify BlenderForge HTTP server is responsive (only if Blender is running)**

Run in PowerShell:
```powershell
try { (Invoke-RestMethod "http://localhost:8400/bf/status") | ConvertTo-Json -Depth 3 } catch { Write-Output "BlenderForge not running â€” start Blender to enable" }
```
Expected: either a JSON status response (server up) OR the "not running" message. Either is fine for tool development â€” server is only needed during integration testing.

- [ ] **Step 0.4: Create the `blender/` artifact directory in (workspace-root)**

Run in PowerShell:
```powershell
New-Item -ItemType Directory -Force "blender/snapshots"
```
Expected: directory created (or already exists).

---

## Task 1: aerospace.py module skeleton + register_tools stub

**Files:**
- Create: `<blender-addons>/BlenderForge/tools/aerospace.py`

- [ ] **Step 1.1: Create the module file with shared imports + register_tools stub**

Write the file:

```python
"""
BlenderForge Aerospace Tools â€” parametric primitives for ultralight eVTOL design.

5 tools supporting the OC Open Source Family of aircraft (OCFlyer-Lite, OCRacer,
OCRotator). Authored 2026-05-20 per
docs/specs/blender-design.md.
"""

import math
import bpy
import bmesh
from mathutils import Vector, Matrix

from ..core.tool_registry import (
    BlenderForgeTool,
    ToolAnnotations,
    ToolParameter,
    ToolResult,
)


# ---------------------------------------------------------------------------
# Material density LUT (kg/m^3) â€” used by aerospace_mass_readout
# ---------------------------------------------------------------------------

MATERIAL_DENSITY = {
    "6061_T6_Al":              2700.0,   # frame tubes, wing spars, motor mount plates
    "4130_steel":              7850.0,   # pilot cage cluster tubes
    "CF_composite_cured":      1600.0,   # cockpit pod hull, canopy structure
    "EPS_foam":                  32.0,   # flotation, hull core
    "petg_3d_print":           1270.0,   # printed bracket joints
}

# Sheet/surface materials measured as kg/m^2 (NOT density) â€” handled separately
SHEET_DENSITY_KG_PER_M2 = {
    "polyfiber_dacron_covered":  0.18,   # wing skin, body fairings
}

# Motor mass overrides (kg) â€” looked up by motor_model parameter on motor_pod tool
MOTOR_MASS_KG = {
    "U13II_Pro":  1.50,   # T-Motor U13II Pro KV80 â€” OCFlyer main motors
    "MN705S":     0.85,   # T-Motor MN705S â€” DEPOD wing fans, OCRacer Hobby
    "MAD_M50_X12": 1.80,  # MAD M50 X12 â€” OCRacer Mod
}

# Part-103 regulatory mass caps (kg)
REGULATION_CAP_KG = {
    "Part_103_strict":            115.0,  # empty weight (core), no safety exclusions
    "Part_103_safety_exclusion":  115.0,  # 115 + 31 kg BRS/flotation excluded by claim
    "EAB":                        float("inf"),  # experimental amateur-built, no cap
}


# ---------------------------------------------------------------------------
# Tool classes (filled in by subsequent tasks)
# ---------------------------------------------------------------------------

# Task 2: AerospaceMotorPod
# Task 3: AerospaceAirfoilNaca
# Task 4: AerospaceWingRibStack
# Task 5: AerospaceTubeFrame
# Task 6: AerospaceMassReadout


def register_tools(registry):
    """Register aerospace tools with the BlenderForge tool registry."""
    # Each subsequent task adds one line here.
    pass
```

- [ ] **Step 1.2: Verify the file imports cleanly (no syntax errors)**

Run in PowerShell (uses the system Python to syntax-check):
```powershell
python -c "import ast; ast.parse(open('<blender-addons>/BlenderForge/tools/aerospace.py').read())"
```
Expected: no output (syntax OK).

- [ ] **Step 1.3: Commit the skeleton**

```powershell
# (optional) git commit in the BlenderForge plugin repo:`ngit add tools/aerospace.py
# (optional) git commit in the BlenderForge plugin repo:`ngit commit -m "feat(aerospace): skeleton module + density LUTs + register_tools stub"
```
Expected: 1 file, ~60 insertions. (NOTE: BlenderForge addon directory may or may not be a git repo. If `git status` errors, skip the commit step and proceed; the user will batch-commit later.)

---

## Task 2: aerospace_motor_pod

**Files:**
- Modify: `BlenderForge/tools/aerospace.py` (add `AerospaceMotorPod` class)

Generates motor + propeller + mount-plate cluster as a parented Blender object hierarchy.

- [ ] **Step 2.1: Add the `AerospaceMotorPod` class**

Insert into `aerospace.py` after the existing `# Task 2:` comment, before `# Task 3:`:

```python
class AerospaceMotorPod(BlenderForgeTool):
    """Generate a motor + prop + mount-plate cluster for an eVTOL aircraft."""

    def get_info(self):
        return {
            "name": "aerospace_motor_pod",
            "description": (
                "Generate a parametric motor pod (motor body + propeller + mount plate) "
                "as an empty parent with three child meshes. Used 8-16x per OC Family vehicle."
            ),
            "category": "Aerospace",
            "parameters": [
                ToolParameter("motor_model", "string",
                              "One of: U13II_Pro, MN705S, MAD_M50_X12",
                              default="U13II_Pro"),
                ToolParameter("prop_diameter_in", "number",
                              "Propeller diameter in inches (e.g. 18, 22, 26)",
                              default=22),
                ToolParameter("prop_rotation", "string",
                              "CW or CCW (drives blade pitch direction + visual marker)",
                              default="CW"),
                ToolParameter("mount_axis", "string",
                              "Thrust axis: Z+ (upward, default), Y+, X+",
                              default="Z+"),
                ToolParameter("location", "array",
                              "World location [x, y, z] in meters",
                              default=[0.0, 0.0, 0.0]),
                ToolParameter("name", "string",
                              "Object name prefix (suffixed with _<index>)",
                              default="MotorPod"),
            ],
            "annotations": ToolAnnotations.modifying(),
            "product_code": "BLDR",
            "family": "BlenderForge",
            "tier": "base",
        }

    def execute(self, params):
        motor_model = self.get_optional_string(params, "motor_model", "U13II_Pro")
        if motor_model not in MOTOR_MASS_KG:
            return ToolResult.error(
                f"Unknown motor_model '{motor_model}'. Must be one of: {list(MOTOR_MASS_KG)}"
            )

        prop_d_in = self.get_optional_float(params, "prop_diameter_in", 22.0)
        prop_d_m = prop_d_in * 0.0254

        rotation = self.get_optional_string(params, "prop_rotation", "CW").upper()
        if rotation not in ("CW", "CCW"):
            return ToolResult.error(f"prop_rotation must be CW or CCW, got '{rotation}'")

        location = params.get("location", [0.0, 0.0, 0.0])
        if not (isinstance(location, (list, tuple)) and len(location) == 3):
            return ToolResult.error("location must be a 3-element [x, y, z] array")
        loc = Vector([float(c) for c in location])

        base_name = self.get_optional_string(params, "name", "MotorPod")
        index = self._next_index(base_name)
        pod_name = f"{base_name}_{index}"

        try:
            # Parent empty
            parent = bpy.data.objects.new(pod_name, None)
            parent.empty_display_type = 'ARROWS'
            parent.empty_display_size = 0.1
            parent.location = loc
            bpy.context.collection.objects.link(parent)

            # Motor body (cylinder, ~120mm OD Ã— 60mm tall for U13II-class)
            motor_d = {"U13II_Pro": 0.120, "MN705S": 0.090, "MAD_M50_X12": 0.140}[motor_model]
            motor_h = {"U13II_Pro": 0.060, "MN705S": 0.045, "MAD_M50_X12": 0.075}[motor_model]
            bpy.ops.mesh.primitive_cylinder_add(
                radius=motor_d / 2, depth=motor_h,
                location=loc + Vector((0, 0, motor_h / 2)),
            )
            motor = bpy.context.active_object
            motor.name = f"{pod_name}_Motor"
            motor.parent = parent
            motor.matrix_parent_inverse = parent.matrix_world.inverted()
            motor["bf_material"] = "6061_T6_Al"  # mount housing assumption
            motor["bf_mass_override_kg"] = MOTOR_MASS_KG[motor_model]

            # Propeller (flat disc with thin extrusion for visibility)
            bpy.ops.mesh.primitive_circle_add(
                radius=prop_d_m / 2, fill_type='NGON',
                location=loc + Vector((0, 0, motor_h + 0.01)),
            )
            prop = bpy.context.active_object
            prop.name = f"{pod_name}_Prop"
            prop.parent = parent
            prop.matrix_parent_inverse = parent.matrix_world.inverted()
            prop["bf_material"] = "CF_composite_cured"
            prop["bf_rotation"] = rotation
            # Rough prop mass: 22" CF prop ~0.6 kg, scales ~linearly with diameter
            prop["bf_mass_override_kg"] = 0.6 * (prop_d_in / 22.0)

            # Mount plate (square, ~150mm Ã— 150mm Ã— 5mm Al)
            plate_side = max(motor_d * 1.3, 0.150)
            bpy.ops.mesh.primitive_cube_add(
                size=plate_side, location=loc + Vector((0, 0, -0.0025)),
            )
            plate = bpy.context.active_object
            plate.dimensions = (plate_side, plate_side, 0.005)
            plate.name = f"{pod_name}_MountPlate"
            plate.parent = parent
            plate.matrix_parent_inverse = parent.matrix_world.inverted()
            plate["bf_material"] = "6061_T6_Al"

            return ToolResult.ok(
                f"Created motor pod '{pod_name}' (motor={motor_model}, prop={prop_d_in}in {rotation})",
                data={
                    "parent": pod_name,
                    "children": [motor.name, prop.name, plate.name],
                    "motor_model": motor_model,
                    "prop_diameter_in": prop_d_in,
                    "prop_rotation": rotation,
                    "location": list(loc),
                },
            )
        except Exception as exc:
            return ToolResult.error(f"Failed to create motor pod: {exc}")

    @staticmethod
    def _next_index(base_name):
        """Find the next available index for a name like 'MotorPod_<n>'."""
        existing = [o.name for o in bpy.data.objects if o.name.startswith(f"{base_name}_")]
        used = set()
        for n in existing:
            try:
                used.add(int(n.rsplit("_", 1)[1]))
            except (ValueError, IndexError):
                continue
        i = 0
        while i in used:
            i += 1
        return i
```

- [ ] **Step 2.2: Register the tool in `register_tools()` at the bottom of the file**

Edit the `register_tools` function:
```python
def register_tools(registry):
    """Register aerospace tools with the BlenderForge tool registry."""
    registry.register(AerospaceMotorPod())
```

- [ ] **Step 2.3: Verify file still parses**

Run in PowerShell:
```powershell
python -c "import ast; ast.parse(open('<blender-addons>/BlenderForge/tools/aerospace.py').read())"
```
Expected: no output.

- [ ] **Step 2.4: Commit**

```powershell
# (optional) git commit in the BlenderForge plugin repo:`ngit add tools/aerospace.py
# (optional) git commit in the BlenderForge plugin repo:`ngit commit -m "feat(aerospace): aerospace_motor_pod tool"
```
(Skip if BlenderForge is not a git repo.)

---

## Task 3: aerospace_airfoil_naca

**Files:**
- Modify: `BlenderForge/tools/aerospace.py` (add `AerospaceAirfoilNaca` class + helper)

Generate a NACA 4-digit airfoil profile as a 2D mesh in the XY plane (chord along +X, thickness in Â±Y).

- [ ] **Step 3.1: Add a NACA generator helper at module top (after the LUTs)**

Insert into `aerospace.py` after the `REGULATION_CAP_KG` block, before `# Tool classes`:

```python
# ---------------------------------------------------------------------------
# NACA 4-digit airfoil profile generator
# ---------------------------------------------------------------------------

def naca_4digit_profile(code, chord=1.0, n_points=64):
    """Return a list of (x, y) tuples tracing a NACA 4-digit airfoil profile.

    code: e.g. '2412' â€” first digit is max camber %, second is position of max
    camber in tenths, last two are max thickness %.
    chord: chord length in meters.
    n_points: number of points along chord for each surface (upper, lower).

    Returns points in clockwise order starting from trailing edge upper, going
    forward over the top to leading edge, then back along bottom to trailing
    edge â€” closed loop ready for face creation.
    """
    if len(code) != 4 or not code.isdigit():
        raise ValueError(f"NACA code must be 4 digits, got '{code}'")
    m = int(code[0]) / 100.0          # max camber (fraction of chord)
    p = int(code[1]) / 10.0           # position of max camber
    t = int(code[2:4]) / 100.0        # max thickness (fraction of chord)

    upper, lower = [], []
    for i in range(n_points):
        # Cosine spacing â€” more points near LE
        beta = math.pi * i / (n_points - 1)
        x = (1.0 - math.cos(beta)) / 2.0  # 0..1

        # Thickness distribution (NACA 4-digit, standard formula)
        yt = 5.0 * t * (
            0.2969 * math.sqrt(x)
            - 0.1260 * x
            - 0.3516 * x * x
            + 0.2843 * x * x * x
            - 0.1015 * x * x * x * x
        )

        # Camber line
        if m == 0 or p == 0:
            yc, theta = 0.0, 0.0
        elif x < p:
            yc = (m / (p * p)) * (2 * p * x - x * x)
            dyc = (2 * m / (p * p)) * (p - x)
            theta = math.atan(dyc)
        else:
            yc = (m / ((1 - p) ** 2)) * ((1 - 2 * p) + 2 * p * x - x * x)
            dyc = (2 * m / ((1 - p) ** 2)) * (p - x)
            theta = math.atan(dyc)

        upper.append((x - yt * math.sin(theta), yc + yt * math.cos(theta)))
        lower.append((x + yt * math.sin(theta), yc - yt * math.cos(theta)))

    # Scale by chord, assemble closed loop (TE upper -> LE -> TE lower)
    pts = [(p[0] * chord, p[1] * chord) for p in reversed(upper)] \
        + [(p[0] * chord, p[1] * chord) for p in lower[1:]]
    return pts
```

- [ ] **Step 3.2: Add the `AerospaceAirfoilNaca` class**

Insert after the `AerospaceMotorPod` class, before `# Task 4:` comment:

```python
class AerospaceAirfoilNaca(BlenderForgeTool):
    """Generate a NACA 4-digit airfoil profile as a 2D mesh."""

    def get_info(self):
        return {
            "name": "aerospace_airfoil_naca",
            "description": (
                "Generate a NACA 4-digit airfoil profile as a flat 2D mesh in the XY "
                "plane (chord along +X). Used as input to aerospace_wing_rib_stack."
            ),
            "category": "Aerospace",
            "parameters": [
                ToolParameter("naca_code", "string",
                              "4-digit NACA code (e.g. '2412', '0012', '4412')",
                              default="2412"),
                ToolParameter("chord_m", "number",
                              "Chord length in meters",
                              default=1.5),
                ToolParameter("resolution", "number",
                              "Number of points along chord per surface (32-256)",
                              default=64),
                ToolParameter("name", "string",
                              "Object name",
                              default="Airfoil"),
            ],
            "annotations": ToolAnnotations.modifying(),
            "product_code": "BLDR",
            "family": "BlenderForge",
            "tier": "base",
        }

    def execute(self, params):
        code = self.get_optional_string(params, "naca_code", "2412")
        chord = self.get_optional_float(params, "chord_m", 1.5)
        n_points = int(self.get_optional_float(params, "resolution", 64))
        n_points = max(32, min(n_points, 256))
        name = self.get_optional_string(params, "name", "Airfoil")

        if chord <= 0:
            return ToolResult.error(f"chord_m must be positive, got {chord}")

        try:
            pts = naca_4digit_profile(code, chord=chord, n_points=n_points)
        except ValueError as exc:
            return ToolResult.error(str(exc))

        try:
            mesh = bpy.data.meshes.new(name)
            obj = bpy.data.objects.new(name, mesh)
            bpy.context.collection.objects.link(obj)

            bm = bmesh.new()
            verts = [bm.verts.new((p[0], p[1], 0.0)) for p in pts]
            bm.faces.new(verts)
            bm.to_mesh(mesh)
            bm.free()

            obj["bf_naca_code"] = code
            obj["bf_chord_m"] = chord

            return ToolResult.ok(
                f"Created NACA-{code} airfoil '{obj.name}' (chord={chord}m, {len(pts)} pts)",
                data={
                    "object_name": obj.name,
                    "naca_code": code,
                    "chord_m": chord,
                    "vertex_count": len(pts),
                },
            )
        except Exception as exc:
            return ToolResult.error(f"Failed to build airfoil mesh: {exc}")
```

- [ ] **Step 3.3: Register the tool**

Edit `register_tools` to add the new registration line:
```python
def register_tools(registry):
    """Register aerospace tools with the BlenderForge tool registry."""
    registry.register(AerospaceMotorPod())
    registry.register(AerospaceAirfoilNaca())
```

- [ ] **Step 3.4: Verify parse + commit**

```powershell
python -c "import ast; ast.parse(open('<blender-addons>/BlenderForge/tools/aerospace.py').read())"
# (optional) git commit in the BlenderForge plugin repo:`ngit add tools/aerospace.py
# (optional) git commit in the BlenderForge plugin repo:`ngit commit -m "feat(aerospace): aerospace_airfoil_naca tool + NACA 4-digit profile helper"
```

---

## Task 4: aerospace_wing_rib_stack

**Files:**
- Modify: `BlenderForge/tools/aerospace.py` (add `AerospaceWingRibStack` class)

Sweep an airfoil profile along a spar axis to produce a rib array + outer skin shell.

- [ ] **Step 4.1: Add the `AerospaceWingRibStack` class**

Insert after `AerospaceAirfoilNaca`, before `# Task 5:` comment:

```python
class AerospaceWingRibStack(BlenderForgeTool):
    """Sweep an airfoil profile along a span to produce rib array + outer skin shell."""

    def get_info(self):
        return {
            "name": "aerospace_wing_rib_stack",
            "description": (
                "Build a parametric wing from an airfoil profile: rib array along the "
                "span + outer skin shell. Applies dihedral, incidence, and taper. "
                "Inputs the named airfoil mesh from aerospace_airfoil_naca."
            ),
            "category": "Aerospace",
            "parameters": [
                ToolParameter("airfoil_object", "string",
                              "Name of an existing airfoil mesh (from aerospace_airfoil_naca)",
                              required=True),
                ToolParameter("span_m", "number",
                              "Wing span in meters (tip to tip, full wing)",
                              default=4.1),
                ToolParameter("rib_count", "number",
                              "Number of ribs across full span (odd â†’ symmetric)",
                              default=9),
                ToolParameter("dihedral_deg", "number",
                              "Dihedral angle in degrees",
                              default=3.0),
                ToolParameter("incidence_deg", "number",
                              "Angle-of-incidence at root in degrees",
                              default=0.0),
                ToolParameter("taper_ratio", "number",
                              "Tip chord / root chord (1.0 = rectangular)",
                              default=1.0),
                ToolParameter("skin_thickness_mm", "number",
                              "Polyfiber Dacron skin shell thickness (mm)",
                              default=0.3),
                ToolParameter("name", "string",
                              "Object name prefix",
                              default="Wing"),
                ToolParameter("location", "array",
                              "World location [x, y, z] of wing root center",
                              default=[0.0, 0.0, 0.0]),
            ],
            "annotations": ToolAnnotations.modifying(),
            "product_code": "BLDR",
            "family": "BlenderForge",
            "tier": "base",
        }

    def execute(self, params):
        airfoil_name, err = self.get_required_string(params, "airfoil_object")
        if err:
            return err
        airfoil_obj = bpy.data.objects.get(airfoil_name)
        if airfoil_obj is None:
            return ToolResult.error(f"Airfoil object '{airfoil_name}' not found")

        span = self.get_optional_float(params, "span_m", 4.1)
        rib_count = max(2, int(self.get_optional_float(params, "rib_count", 9)))
        dihedral = math.radians(self.get_optional_float(params, "dihedral_deg", 3.0))
        incidence = math.radians(self.get_optional_float(params, "incidence_deg", 0.0))
        taper = self.get_optional_float(params, "taper_ratio", 1.0)
        skin_mm = self.get_optional_float(params, "skin_thickness_mm", 0.3)
        name = self.get_optional_string(params, "name", "Wing")

        loc_param = params.get("location", [0.0, 0.0, 0.0])
        loc = Vector([float(c) for c in loc_param])

        try:
            # Parent empty
            parent = bpy.data.objects.new(name, None)
            parent.empty_display_type = 'PLAIN_AXES'
            parent.empty_display_size = 0.2
            parent.location = loc
            bpy.context.collection.objects.link(parent)

            # Source airfoil verts (root, chord = airfoil's stored chord)
            root_chord = airfoil_obj.get("bf_chord_m", 1.0)
            mesh = airfoil_obj.data
            src_verts = [Vector((v.co.x, v.co.y, 0.0)) for v in mesh.vertices]

            # Build ribs across span
            rib_objects = []
            for i in range(rib_count):
                # i=0 is one tip, i=(rib_count-1) is other tip; root is the centerline
                center = i / (rib_count - 1)  # 0..1
                signed = (center - 0.5) * 2.0  # -1..+1 from one tip to the other
                y_span = signed * (span / 2.0)
                z_dihedral = abs(signed) * (span / 2.0) * math.sin(dihedral)

                # Taper: chord scales linearly from root (signed=0) to tip
                local_taper = 1.0 - (abs(signed) * (1.0 - taper))
                local_chord = root_chord * local_taper
                scale = local_chord / root_chord

                # Build rib mesh
                rib_mesh = bpy.data.meshes.new(f"{name}_Rib_{i}")
                bm = bmesh.new()
                verts = []
                for v in src_verts:
                    # Apply incidence rotation about Y (pitch the rib up)
                    cx = v.x * math.cos(incidence) - v.z * math.sin(incidence)
                    cz = v.x * math.sin(incidence) + v.z * math.cos(incidence)
                    cy = v.y
                    # Scale by chord taper, translate to spanwise position
                    nv = bm.verts.new((cx * scale, y_span, cz * scale + z_dihedral))
                    verts.append(nv)
                bm.faces.new(verts)
                bm.to_mesh(rib_mesh)
                bm.free()

                rib_obj = bpy.data.objects.new(f"{name}_Rib_{i}", rib_mesh)
                rib_obj.parent = parent
                rib_obj["bf_material"] = "6061_T6_Al"
                bpy.context.collection.objects.link(rib_obj)
                rib_objects.append(rib_obj)

            # Spar â€” single thick line down centerline of ribs at quarter chord
            spar_y = [-(span / 2.0), span / 2.0]
            spar_z = [(span / 2.0) * math.sin(dihedral), (span / 2.0) * math.sin(dihedral)]
            spar_x = root_chord * 0.25  # quarter chord
            spar_mesh = bpy.data.meshes.new(f"{name}_Spar")
            bm = bmesh.new()
            v0 = bm.verts.new((spar_x, spar_y[0], spar_z[0]))
            v1 = bm.verts.new((spar_x, spar_y[1], spar_z[1]))
            bm.edges.new((v0, v1))
            bm.to_mesh(spar_mesh)
            bm.free()
            spar_obj = bpy.data.objects.new(f"{name}_Spar", spar_mesh)
            spar_obj.parent = parent
            spar_obj["bf_material"] = "6061_T6_Al"
            bpy.context.collection.objects.link(spar_obj)

            # Skin â€” lofted shell over ribs (skin_oriented_surface)
            # For Pass 1 we use a SOLIDIFY-style approximation: bridge edge loops
            # between adjacent rib face outlines.
            skin_mesh = bpy.data.meshes.new(f"{name}_Skin")
            bm = bmesh.new()
            ring_verts = []
            for rib_obj in rib_objects:
                rib_verts = [bm.verts.new(rib_obj.matrix_world @ v.co) for v in rib_obj.data.vertices]
                ring_verts.append(rib_verts)
            # Bridge consecutive rings
            for i in range(len(ring_verts) - 1):
                ring_a = ring_verts[i]
                ring_b = ring_verts[i + 1]
                n = min(len(ring_a), len(ring_b))
                for j in range(n - 1):
                    bm.faces.new([ring_a[j], ring_a[j + 1], ring_b[j + 1], ring_b[j]])
            bm.to_mesh(skin_mesh)
            bm.free()
            skin_obj = bpy.data.objects.new(f"{name}_Skin", skin_mesh)
            skin_obj.parent = parent
            skin_obj["bf_material"] = "polyfiber_dacron_covered"
            skin_obj["bf_sheet_thickness_m"] = skin_mm / 1000.0
            bpy.context.collection.objects.link(skin_obj)

            return ToolResult.ok(
                f"Created wing '{name}' (span={span}m, {rib_count} ribs, dihedral={math.degrees(dihedral):.1f}Â°)",
                data={
                    "parent": parent.name,
                    "rib_count": rib_count,
                    "span_m": span,
                    "root_chord_m": root_chord,
                    "skin_object": skin_obj.name,
                    "spar_object": spar_obj.name,
                },
            )
        except Exception as exc:
            return ToolResult.error(f"Failed to build wing: {exc}")
```

- [ ] **Step 4.2: Register the tool**

```python
def register_tools(registry):
    """Register aerospace tools with the BlenderForge tool registry."""
    registry.register(AerospaceMotorPod())
    registry.register(AerospaceAirfoilNaca())
    registry.register(AerospaceWingRibStack())
```

- [ ] **Step 4.3: Verify parse + commit**

```powershell
python -c "import ast; ast.parse(open('<blender-addons>/BlenderForge/tools/aerospace.py').read())"
# (optional) git commit in the BlenderForge plugin repo:`ngit add tools/aerospace.py
# (optional) git commit in the BlenderForge plugin repo:`ngit commit -m "feat(aerospace): aerospace_wing_rib_stack tool"
```

---

## Task 5: aerospace_tube_frame

**Files:**
- Modify: `BlenderForge/tools/aerospace.py` (add `AerospaceTubeFrame` class)

Build a tube space-frame from a node graph (points + connectivity).

- [ ] **Step 5.1: Add the `AerospaceTubeFrame` class**

Insert after `AerospaceWingRibStack`, before `# Task 6:` comment:

```python
class AerospaceTubeFrame(BlenderForgeTool):
    """Build a tube space-frame from a node graph (points + edges)."""

    def get_info(self):
        return {
            "name": "aerospace_tube_frame",
            "description": (
                "Build an aluminum or 4130-steel tube space-frame from a node graph. "
                "Each node is an [x,y,z] intersection point; each edge connects two "
                "nodes with a given OD/wall. Cluster joints (Nâ‰¥3 tubes meeting) are "
                "generated as either welded fillets or 3D-printed brackets."
            ),
            "category": "Aerospace",
            "parameters": [
                ToolParameter("nodes", "array",
                              "Array of [x,y,z] triples (intersection points, meters)",
                              required=True),
                ToolParameter("edges", "array",
                              "Array of [a_index, b_index, OD_mm, wall_mm]",
                              required=True),
                ToolParameter("joint_style", "string",
                              "welded (smooth fillet) or 3d_printed (printable bracket)",
                              default="welded"),
                ToolParameter("material", "string",
                              "6061_T6_Al (booms, frame) or 4130_steel (pilot cage)",
                              default="6061_T6_Al"),
                ToolParameter("name", "string",
                              "Object name prefix",
                              default="Frame"),
            ],
            "annotations": ToolAnnotations.modifying(),
            "product_code": "BLDR",
            "family": "BlenderForge",
            "tier": "base",
        }

    def execute(self, params):
        nodes_raw = params.get("nodes")
        edges_raw = params.get("edges")
        if not nodes_raw or not edges_raw:
            return ToolResult.error("Both 'nodes' and 'edges' parameters are required")

        try:
            nodes = [Vector([float(c) for c in n]) for n in nodes_raw]
        except Exception as exc:
            return ToolResult.error(f"Failed to parse nodes: {exc}")

        try:
            edges = [(int(e[0]), int(e[1]), float(e[2]), float(e[3])) for e in edges_raw]
        except Exception as exc:
            return ToolResult.error(f"Failed to parse edges (need [a,b,OD_mm,wall_mm]): {exc}")

        material = self.get_optional_string(params, "material", "6061_T6_Al")
        if material not in MATERIAL_DENSITY:
            return ToolResult.error(
                f"Unknown material '{material}'. Must be one of: {list(MATERIAL_DENSITY)}"
            )

        joint_style = self.get_optional_string(params, "joint_style", "welded").lower()
        if joint_style not in ("welded", "3d_printed"):
            return ToolResult.error(f"joint_style must be welded or 3d_printed, got '{joint_style}'")

        name = self.get_optional_string(params, "name", "Frame")

        try:
            parent = bpy.data.objects.new(name, None)
            parent.empty_display_type = 'PLAIN_AXES'
            parent.empty_display_size = 0.2
            bpy.context.collection.objects.link(parent)

            tube_objects = []
            for i, (a_idx, b_idx, od_mm, wall_mm) in enumerate(edges):
                if a_idx >= len(nodes) or b_idx >= len(nodes):
                    return ToolResult.error(
                        f"Edge {i} references node index out of range ({a_idx}, {b_idx} vs {len(nodes)} nodes)"
                    )
                a, b = nodes[a_idx], nodes[b_idx]
                length = (b - a).length
                if length < 1e-4:
                    continue
                radius_outer = od_mm / 2000.0
                # Create cylinder along Z then rotate to align with (b-a)
                bpy.ops.mesh.primitive_cylinder_add(
                    radius=radius_outer, depth=length,
                    vertices=12,
                )
                tube = bpy.context.active_object
                tube.name = f"{name}_Tube_{i}"
                # Move and orient
                midpoint = (a + b) / 2.0
                tube.location = midpoint
                direction = (b - a).normalized()
                # Default cylinder is along +Z; rotate +Z onto direction
                z_axis = Vector((0, 0, 1))
                if direction != z_axis and direction != -z_axis:
                    rot_axis = z_axis.cross(direction)
                    rot_angle = z_axis.angle(direction)
                    tube.rotation_mode = 'AXIS_ANGLE'
                    tube.rotation_axis_angle = (rot_angle, *rot_axis.normalized())
                elif direction == -z_axis:
                    tube.rotation_mode = 'AXIS_ANGLE'
                    tube.rotation_axis_angle = (math.pi, 1, 0, 0)

                tube.parent = parent
                tube.matrix_parent_inverse = parent.matrix_world.inverted()
                tube["bf_material"] = material
                tube["bf_od_mm"] = od_mm
                tube["bf_wall_mm"] = wall_mm
                tube["bf_length_m"] = length
                # Effective tube cross-section: pi * ((OD/2)^2 - ((OD-2*wall)/2)^2)
                outer_r = od_mm / 2.0
                inner_r = max(0.0, (od_mm - 2 * wall_mm) / 2.0)
                tube["bf_cross_section_m2"] = math.pi * ((outer_r * outer_r) - (inner_r * inner_r)) / 1e6
                tube_objects.append(tube)

            # Joint markers â€” small spheres at each node, sized for visual joint indication
            for i, node in enumerate(nodes):
                tube_count = sum(1 for e in edges if e[0] == i or e[1] == i)
                if tube_count >= 3:
                    bpy.ops.mesh.primitive_uv_sphere_add(
                        radius=0.02 if joint_style == "welded" else 0.04,
                        location=node,
                    )
                    joint = bpy.context.active_object
                    joint.name = f"{name}_Joint_{i}"
                    joint.parent = parent
                    joint.matrix_parent_inverse = parent.matrix_world.inverted()
                    joint["bf_material"] = "petg_3d_print" if joint_style == "3d_printed" else material
                    joint["bf_joint_style"] = joint_style
                    joint["bf_tube_count"] = tube_count

            return ToolResult.ok(
                f"Created tube frame '{name}' ({len(tube_objects)} tubes, {len(nodes)} nodes, {material})",
                data={
                    "parent": parent.name,
                    "tube_count": len(tube_objects),
                    "node_count": len(nodes),
                    "material": material,
                    "joint_style": joint_style,
                },
            )
        except Exception as exc:
            return ToolResult.error(f"Failed to build tube frame: {exc}")
```

- [ ] **Step 5.2: Register the tool**

```python
def register_tools(registry):
    """Register aerospace tools with the BlenderForge tool registry."""
    registry.register(AerospaceMotorPod())
    registry.register(AerospaceAirfoilNaca())
    registry.register(AerospaceWingRibStack())
    registry.register(AerospaceTubeFrame())
```

- [ ] **Step 5.3: Verify parse + commit**

```powershell
python -c "import ast; ast.parse(open('<blender-addons>/BlenderForge/tools/aerospace.py').read())"
# (optional) git commit in the BlenderForge plugin repo:`ngit add tools/aerospace.py
# (optional) git commit in the BlenderForge plugin repo:`ngit commit -m "feat(aerospace): aerospace_tube_frame tool"
```

---

## Task 6: aerospace_mass_readout

**Files:**
- Modify: `BlenderForge/tools/aerospace.py` (add `AerospaceMassReadout` class)

Sum mass Ã— CG for selected objects using material density LUT, report Part-103 compliance.

- [ ] **Step 6.1: Add the `AerospaceMassReadout` class**

Insert after `AerospaceTubeFrame`:

```python
class AerospaceMassReadout(BlenderForgeTool):
    """Compute total mass + center-of-gravity for selected objects; check Part-103."""

    def get_info(self):
        return {
            "name": "aerospace_mass_readout",
            "description": (
                "Sum mass Ã— CG for selected objects using material density LUT + "
                "per-object overrides. Reports MTOW headroom against Part-103 caps. "
                "Read-only: no mesh side-effects."
            ),
            "category": "Aerospace",
            "parameters": [
                ToolParameter("selection", "string",
                              "active_collection | selected_objects | <collection_name>",
                              default="active_collection"),
                ToolParameter("material_overrides", "object",
                              "Map of {object_name: material_key} for per-object overrides",
                              default={}),
                ToolParameter("regulation_target", "string",
                              "Part_103_strict | Part_103_safety_exclusion | EAB",
                              default="Part_103_strict"),
                ToolParameter("include_pilot_kg", "number",
                              "Pilot mass added to MTOW calculation",
                              default=80.0),
            ],
            "annotations": ToolAnnotations.read_only(),
            "product_code": "BLDR",
            "family": "BlenderForge",
            "tier": "base",
        }

    def execute(self, params):
        selection = self.get_optional_string(params, "selection", "active_collection")
        overrides = params.get("material_overrides", {})
        if not isinstance(overrides, dict):
            return ToolResult.error("material_overrides must be an object/dict")

        reg = self.get_optional_string(params, "regulation_target", "Part_103_strict")
        if reg not in REGULATION_CAP_KG:
            return ToolResult.error(
                f"Unknown regulation_target '{reg}'. Must be one of: {list(REGULATION_CAP_KG)}"
            )

        pilot_kg = self.get_optional_float(params, "include_pilot_kg", 80.0)

        # Resolve object selection
        objects = self._resolve_selection(selection)
        if objects is None:
            return ToolResult.error(f"Could not resolve selection '{selection}'")

        # Compute mass + CG
        total_mass = 0.0
        cg_weighted = Vector((0.0, 0.0, 0.0))
        breakdown = []

        for obj in objects:
            if obj.type != 'MESH':
                continue

            # Determine material
            mat = overrides.get(obj.name) or obj.get("bf_material") or "6061_T6_Al"

            # Mass: prefer explicit override, then sheet density Ã— surface area,
            # then density Ã— volume
            mass = obj.get("bf_mass_override_kg")
            if mass is None:
                if mat in SHEET_DENSITY_KG_PER_M2:
                    # Sheet material â€” use surface area Ã— kg/m^2
                    sheet_thickness = obj.get("bf_sheet_thickness_m", 0.0003)
                    surface_area = self._mesh_surface_area(obj)
                    mass = surface_area * SHEET_DENSITY_KG_PER_M2[mat]
                elif mat in MATERIAL_DENSITY:
                    volume = self._mesh_volume(obj)
                    mass = volume * MATERIAL_DENSITY[mat]
                else:
                    mass = 0.0  # unknown material â€” skip

            # CG contribution
            cg_world = obj.matrix_world.translation
            cg_weighted += cg_world * mass
            total_mass += mass

            breakdown.append({
                "name": obj.name,
                "mass_kg": round(mass, 3),
                "material": mat,
                "volume_m3": round(self._mesh_volume(obj), 6) if mat in MATERIAL_DENSITY else None,
            })

        cg = (cg_weighted / total_mass) if total_mass > 0 else Vector((0, 0, 0))

        cap = REGULATION_CAP_KG[reg]
        margin = cap - total_mass
        passes = total_mass <= cap

        return ToolResult.ok(
            f"Mass readout: {total_mass:.2f} kg ({len(breakdown)} objects), "
            f"{reg}: {'PASS' if passes else 'FAIL'} (cap={cap if cap != float('inf') else 'EAB-no-cap'} kg, margin={margin:.2f} kg)",
            data={
                "total_mass_kg": round(total_mass, 3),
                "cg_xyz_m": [round(c, 4) for c in cg],
                "per_component_breakdown": breakdown,
                "regulation_check": {
                    "target": reg,
                    "cap_kg": cap if cap != float("inf") else None,
                    "current_kg": round(total_mass, 3),
                    "margin_kg": round(margin, 3) if cap != float("inf") else None,
                    "pass": passes,
                },
                "mtow_kg": round(total_mass + pilot_kg, 3),
            },
        )

    @staticmethod
    def _resolve_selection(spec):
        if spec == "selected_objects":
            return list(bpy.context.selected_objects)
        if spec == "active_collection":
            col = bpy.context.collection
            return list(col.all_objects) if col else []
        # Named collection
        col = bpy.data.collections.get(spec)
        return list(col.all_objects) if col else None

    @staticmethod
    def _mesh_volume(obj):
        """Compute mesh volume in m^3 (axis-aligned bounding-box approximation for Pass 1)."""
        bm = bmesh.new()
        try:
            bm.from_mesh(obj.data)
            bm.transform(obj.matrix_world)
            return abs(bm.calc_volume(signed=True))
        except Exception:
            return 0.0
        finally:
            bm.free()

    @staticmethod
    def _mesh_surface_area(obj):
        """Compute mesh surface area in m^2."""
        bm = bmesh.new()
        try:
            bm.from_mesh(obj.data)
            bm.transform(obj.matrix_world)
            return sum(f.calc_area() for f in bm.faces)
        except Exception:
            return 0.0
        finally:
            bm.free()
```

- [ ] **Step 6.2: Register the tool**

```python
def register_tools(registry):
    """Register aerospace tools with the BlenderForge tool registry."""
    registry.register(AerospaceMotorPod())
    registry.register(AerospaceAirfoilNaca())
    registry.register(AerospaceWingRibStack())
    registry.register(AerospaceTubeFrame())
    registry.register(AerospaceMassReadout())
```

- [ ] **Step 6.3: Verify parse + commit**

```powershell
python -c "import ast; ast.parse(open('<blender-addons>/BlenderForge/tools/aerospace.py').read())"
# (optional) git commit in the BlenderForge plugin repo:`ngit add tools/aerospace.py
# (optional) git commit in the BlenderForge plugin repo:`ngit commit -m "feat(aerospace): aerospace_mass_readout tool (Part-103 compliance check)"
```

---

## Task 7: Register module + smoke test harness + integration test

**Files:**
- Modify: `BlenderForge/core/tool_registry.py` (add "aerospace" to tool_modules)
- Create: `BlenderForge/tools/aerospace_smoke.py` (manual-invoke Level 2 tests)

- [ ] **Step 7.1: Add "aerospace" to the discover_tools list**

Edit `<blender-addons>/BlenderForge/core/tool_registry.py`, find the `tool_modules` list near line 290-322, and add `"aerospace"` as the last entry (or alphabetically â€” place at line 290 for clarity):

Replace:
```python
        tool_modules = [
            "modeling",
```
with:
```python
        tool_modules = [
            "aerospace",
            "modeling",
```

- [ ] **Step 7.2: Create the smoke test harness**

Write `<blender-addons>/BlenderForge/tools/aerospace_smoke.py`:

```python
"""
Aerospace tools Level-2 smoke tests â€” manual invoke only.

Do NOT call from discover_tools(); these tests CREATE GEOMETRY. They're meant
to be run from Blender's Python console (or via /bf/tool/execute_script) after
the addon is reloaded.

Usage in Blender Python console:
    from BlenderForge.tools.aerospace_smoke import run_all
    run_all()
"""

import bpy
from . import aerospace


def _cleanup(*object_names):
    for name in object_names:
        for obj_name in list(bpy.data.objects.keys()):
            if obj_name == name or obj_name.startswith(f"{name}_"):
                obj = bpy.data.objects[obj_name]
                bpy.data.objects.remove(obj, do_unlink=True)


def test_motor_pod():
    tool = aerospace.AerospaceMotorPod()
    result = tool.execute({
        "motor_model": "U13II_Pro",
        "prop_diameter_in": 22,
        "prop_rotation": "CW",
        "location": [0, 0, 0],
        "name": "SmokeMotorPod",
    })
    ok = result.success and "SmokeMotorPod_0" in bpy.data.objects
    children = [o for o in bpy.data.objects if o.name.startswith("SmokeMotorPod_0_")]
    has_three = len(children) == 3
    _cleanup("SmokeMotorPod")
    return ok and has_three, result.message


def test_airfoil_naca():
    tool = aerospace.AerospaceAirfoilNaca()
    result = tool.execute({"naca_code": "2412", "chord_m": 1.5, "name": "SmokeAirfoil"})
    obj = bpy.data.objects.get("SmokeAirfoil")
    has_verts = obj is not None and len(obj.data.vertices) >= 60
    _cleanup("SmokeAirfoil")
    return result.success and has_verts, result.message


def test_wing_rib_stack():
    tool_a = aerospace.AerospaceAirfoilNaca()
    tool_a.execute({"naca_code": "2412", "chord_m": 1.5, "name": "SmokeWingAirfoil"})

    tool = aerospace.AerospaceWingRibStack()
    result = tool.execute({
        "airfoil_object": "SmokeWingAirfoil",
        "span_m": 4.1,
        "rib_count": 5,
        "dihedral_deg": 3.0,
        "incidence_deg": 0.0,
        "name": "SmokeWing",
    })
    has_ribs = sum(1 for o in bpy.data.objects if o.name.startswith("SmokeWing_Rib_")) == 5
    has_skin = "SmokeWing_Skin" in bpy.data.objects
    _cleanup("SmokeWingAirfoil", "SmokeWing")
    return result.success and has_ribs and has_skin, result.message


def test_tube_frame():
    tool = aerospace.AerospaceTubeFrame()
    result = tool.execute({
        "nodes": [[0, 0, 0], [1, 0, 0], [1, 1, 0], [0, 1, 0]],
        "edges": [[0, 1, 50, 2], [1, 2, 50, 2], [2, 3, 50, 2], [3, 0, 50, 2]],
        "material": "6061_T6_Al",
        "name": "SmokeFrame",
    })
    has_tubes = sum(1 for o in bpy.data.objects if o.name.startswith("SmokeFrame_Tube_")) == 4
    _cleanup("SmokeFrame")
    return result.success and has_tubes, result.message


def test_mass_readout():
    # Create a known cube: 1 m^3 of 6061-T6 Al should weigh 2700 kg
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, 0, 0))
    cube = bpy.context.active_object
    cube.name = "SmokeMassCube"
    cube["bf_material"] = "6061_T6_Al"

    tool = aerospace.AerospaceMassReadout()
    result = tool.execute({
        "selection": "selected_objects",
        "regulation_target": "EAB",
    })
    total = result.data.get("total_mass_kg", 0) if result.success else 0
    # Expect ~2700 kg Â±5%
    mass_ok = 2565 <= total <= 2835
    _cleanup("SmokeMassCube")
    return result.success and mass_ok, f"{result.message} (got {total} kg, expected ~2700)"


def run_all():
    tests = [
        ("motor_pod", test_motor_pod),
        ("airfoil_naca", test_airfoil_naca),
        ("wing_rib_stack", test_wing_rib_stack),
        ("tube_frame", test_tube_frame),
        ("mass_readout", test_mass_readout),
    ]
    print("\n[aerospace_smoke] Running 5 Level-2 tests...\n")
    passed = 0
    for name, fn in tests:
        try:
            ok, msg = fn()
            status = "PASS" if ok else "FAIL"
            print(f"  [{status}] {name}: {msg}")
            if ok:
                passed += 1
        except Exception as exc:
            print(f"  [FAIL] {name}: exception: {exc}")
    print(f"\n[aerospace_smoke] {passed}/{len(tests)} tests passed.\n")
    return passed == len(tests)
```

- [ ] **Step 7.3: Reload BlenderForge addon in Blender**

In Blender, navigate to: **Edit â†’ Preferences â†’ Add-ons**, search for "BlenderForge", click the disable checkbox, then re-enable. (Or restart Blender entirely.) Watch the console output for:
```
[BlenderForge] Loaded tools.aerospace
[BlenderForge] Self-test: NN/NN tools passed Level 1
```
Expected: `aerospace` appears in the loaded modules list, no SELF-TEST FAIL messages for the 5 new tools.

- [ ] **Step 7.4: Run the smoke harness from Blender's Python console**

In Blender's Python console (Scripting workspace), type:
```python
from BlenderForge.tools.aerospace_smoke import run_all
run_all()
```

Expected output:
```
[aerospace_smoke] Running 5 Level-2 tests...

  [PASS] motor_pod: Created motor pod 'SmokeMotorPod_0' (motor=U13II_Pro, prop=22in CW)
  [PASS] airfoil_naca: Created NACA-2412 airfoil 'SmokeAirfoil' (chord=1.5m, 127 pts)
  [PASS] wing_rib_stack: Created wing 'SmokeWing' (span=4.1m, 5 ribs, dihedral=3.0Â°)
  [PASS] tube_frame: Created tube frame 'SmokeFrame' (4 tubes, 4 nodes, 6061_T6_Al)
  [PASS] mass_readout: Mass readout: 2700.00 kg (1 objects), EAB: PASS (...) (got 2700.0 kg, expected ~2700)

[aerospace_smoke] 5/5 tests passed.
```
**If any test FAILs:** read the message, fix the offending tool's `execute()` method, re-reload the addon, re-run.

- [ ] **Step 7.5: Verify via HTTP API (sanity check)**

In PowerShell (Blender must be running):
```powershell
$tools = Invoke-RestMethod "http://localhost:8400/bf/tools"
$tools | Where-Object { $_.category -eq "Aerospace" } | Select-Object name, description
```
Expected: 5 tools listed with category "Aerospace".

- [ ] **Step 7.6: Commit the registry change + smoke harness**

```powershell
# (optional) git commit in the BlenderForge plugin repo:`ngit add core/tool_registry.py tools/aerospace_smoke.py
# (optional) git commit in the BlenderForge plugin repo:`ngit commit -m "feat(aerospace): register module + Level-2 smoke test harness"
```

---

## Task 8: Initialize OCFlyer-Family.blend + reference scaffolding

**Files:**
- Create: `blender/OCFlyer-Family.blend`

- [ ] **Step 8.1: Open a fresh Blender session, save as OCFlyer-Family.blend**

In Blender: **File â†’ New â†’ General**. Delete the default Cube, Camera, Light. Then **File â†’ Save As** to:
```
blender/OCFlyer-Family.blend
```

- [ ] **Step 8.2: Set scene units to meters + verify**

In the Properties panel â†’ Scene â†’ Units:
- Unit system: **Metric**
- Length: **Meters**
- Mass: **Kilograms**

In the Python console, verify:
```python
import bpy
print(bpy.context.scene.unit_settings.system, bpy.context.scene.unit_settings.length_unit)
```
Expected: `METRIC METERS`.

- [ ] **Step 8.3: Create the 5 top-level collections**

In Blender's Python console:
```python
import bpy

names = [
    "00_Reference",
    "10_OCFlyer-Lite-Bare",
    "20_OCFlyer-Lite-Standard",
    "30_OCRacer",
    "40_OCRotator",
]
for n in names:
    if n not in bpy.data.collections:
        col = bpy.data.collections.new(n)
        bpy.context.scene.collection.children.link(col)
```

Verify in the Outliner: 5 collections appear under the scene.

- [ ] **Step 8.4: Create sub-collections under `10_OCFlyer-Lite-Bare`**

```python
import bpy

parent = bpy.data.collections["10_OCFlyer-Lite-Bare"]
sub_names = [
    "11_Fuselage_Pod",
    "12_Boom_Frame",
    "13_Motor_Pods",
    "14_Wings_Front",
    "15_Wings_Rear",
    "16_Pilot_Cage",
    "17_Canopy",
    "18_Pivot_Bearing",
]
for n in sub_names:
    if n not in bpy.data.collections:
        col = bpy.data.collections.new(n)
        parent.children.link(col)
```

- [ ] **Step 8.5: Add a 1.75m reference pilot proxy to 00_Reference**

```python
import bpy

# Switch to reference collection
ref_col = bpy.data.collections["00_Reference"]
bpy.context.view_layer.active_layer_collection = bpy.context.view_layer.layer_collection.children["00_Reference"]

# Standing-pilot proxy: cylinder 1.75m tall, 0.4m wide
bpy.ops.mesh.primitive_cylinder_add(radius=0.20, depth=1.75, location=(0, 0, 0.875))
proxy = bpy.context.active_object
proxy.name = "Reference_Pilot_80kg"
proxy["bf_material"] = "EPS_foam"  # placeholder
proxy["bf_mass_override_kg"] = 80.0
```

- [ ] **Step 8.6: Save + commit**

In Blender: **File â†’ Save** (`Ctrl+S`).

In PowerShell:
```powershell
git -C "(workspace-root)" add blender/OCFlyer-Family.blend
git -C "(workspace-root)" commit -m "feat(blender): initialize OCFlyer-Family.blend with 5-collection layout + pilot reference proxy"
```

---

## Task 9: Modeling Chunk 1 â€” Fuselage pod

**Files:**
- Modify: `blender/models/OCFlyer-Family.blend` (add geometry to `11_Fuselage_Pod`)

**Spec target:** 2.5m length Ã— 0.7m width Ã— 0.9m height; CF shell + EPS foam core; ~14 kg.

- [ ] **Step 9.1: Switch active collection to `11_Fuselage_Pod`**

In Blender's outliner, click on the `11_Fuselage_Pod` sub-collection to make it active. Verify in Python console:
```python
import bpy
print(bpy.context.collection.name)
```
Expected: `11_Fuselage_Pod`.

- [ ] **Step 9.2: Build the canoe-form outer hull**

In Blender's Python console (or via `/bf/tool/execute_script`):
```python
import bpy, bmesh
from mathutils import Vector

# Outer hull: stretched ellipsoid (UV sphere scaled non-uniformly)
bpy.ops.mesh.primitive_uv_sphere_add(radius=1.0, location=(0, 0, 0.45))
hull = bpy.context.active_object
hull.name = "Fuselage_Hull_Outer"
hull.scale = (1.25, 0.35, 0.45)  # 2.5m Ã— 0.7m Ã— 0.9m
bpy.ops.object.transform_apply(scale=True)
hull["bf_material"] = "CF_composite_cured"
# Outer shell thickness ~3mm â€” represented by shell volume in mass-readout
hull["bf_sheet_thickness_m"] = 0.003

# Foam core: smaller inner ellipsoid
bpy.ops.mesh.primitive_uv_sphere_add(radius=1.0, location=(0, 0, 0.45))
foam = bpy.context.active_object
foam.name = "Fuselage_Foam_Core"
foam.scale = (1.20, 0.30, 0.40)
bpy.ops.object.transform_apply(scale=True)
foam["bf_material"] = "EPS_foam"
```

- [ ] **Step 9.3: Verify dimensions match spec**

In console:
```python
import bpy
hull = bpy.data.objects["Fuselage_Hull_Outer"]
print(f"Hull dims: L={hull.dimensions.x:.2f}m W={hull.dimensions.y:.2f}m H={hull.dimensions.z:.2f}m")
```
Expected: `Hull dims: L=2.50m W=0.70m H=0.90m`.

- [ ] **Step 9.4: Capture screenshot for verification (4 orthographic + 1 perspective)**

In Blender, in the 3D viewport, press `Numpad 7` (top), `Numpad 1` (front), `Numpad 3` (right side), `Numpad 5` then `0` (camera), and capture each via **View â†’ Viewport Render Image** or by saving the viewport. Save 5 screenshots to:
```
blender/snapshots/chunk1_fuselage_top.png
blender/snapshots/chunk1_fuselage_front.png
blender/snapshots/chunk1_fuselage_side.png
blender/snapshots/chunk1_fuselage_persp.png
blender/snapshots/chunk1_fuselage_with_pilot.png
```
(The last shot includes the reference pilot proxy for scale verification.)

- [ ] **Step 9.5: Run mass readout on the chunk**

In console:
```python
import bpy
from BlenderForge.tools.aerospace import AerospaceMassReadout

# Select only the fuselage objects
bpy.ops.object.select_all(action='DESELECT')
for n in ["Fuselage_Hull_Outer", "Fuselage_Foam_Core"]:
    bpy.data.objects[n].select_set(True)

tool = AerospaceMassReadout()
result = tool.execute({"selection": "selected_objects", "regulation_target": "Part_103_strict"})
print(result.message)
print(result.data)
```
Expected: total_mass_kg roughly 13-17 kg (CF shell + foam core for a 2.5m Ã— 0.7m Ã— 0.9m ellipsoid). If significantly outside this range, hull/foam scale or material assignment is wrong â€” fix before commit.

- [ ] **Step 9.6: Save + commit**

In Blender: **File â†’ Save**.
```powershell
git -C "(workspace-root)" add blender/OCFlyer-Family.blend blender/snapshots/chunk1_*.png
git -C "(workspace-root)" commit -m "feat(blender): OCFlyer-Lite Bare Chunk 1 â€” fuselage pod (CF hull + foam core, ~14 kg)"
```

---

## Task 10: Modeling Chunk 2 â€” Boom frame + motor pod array

**Files:**
- Modify: `blender/models/OCFlyer-Family.blend` (add to `12_Boom_Frame` + `13_Motor_Pods`)

**Spec target:** 2.4m Ã— 3.6m boom frame; 8 motor pods (4 CW + 4 CCW); ~28 kg structural + motor mass.

- [ ] **Step 10.1: Build the boom frame**

Switch active collection to `12_Boom_Frame`, then in console:
```python
import bpy
from BlenderForge.tools.aerospace import AerospaceTubeFrame

# 4 booms forming a 2.4m Ã— 3.6m rectangle, fuselage-centered, 0.5m above ground
# Nodes: 4 corners of the rectangle
nodes = [
    [1.80,  1.20, 0.50],   # 0: front-right
    [1.80, -1.20, 0.50],   # 1: front-left
    [-1.80, -1.20, 0.50],  # 2: rear-left
    [-1.80,  1.20, 0.50],  # 3: rear-right
]
# 4 edges connecting them (perimeter), plus 2 cross-braces to fuselage corners
edges = [
    [0, 1, 50, 2],  # front cross-tube (50mm OD Ã— 2mm wall 6061-T6)
    [1, 2, 50, 2],  # left long-tube
    [2, 3, 50, 2],  # rear cross-tube
    [3, 0, 50, 2],  # right long-tube
]
tool = AerospaceTubeFrame()
result = tool.execute({
    "nodes": nodes,
    "edges": edges,
    "joint_style": "welded",
    "material": "6061_T6_Al",
    "name": "BoomFrame",
})
print(result.message)
```
Expected: `Created tube frame 'BoomFrame' (4 tubes, 4 nodes, 6061_T6_Al)`.

- [ ] **Step 10.2: Place 8 motor pods at boom-tip positions**

Switch active collection to `13_Motor_Pods`, then:
```python
import bpy
from BlenderForge.tools.aerospace import AerospaceMotorPod

# 4 booms Ã— 2 motors per boom = 8 motors total.
# Pattern: motors at the front-half and rear-half of each long-boom (left + right)
# alternating CW/CCW to balance torque.
positions = [
    # Right long-boom (2 motors: front, rear)
    (  1.20,  1.20, 0.55, "CW"),
    ( -1.20,  1.20, 0.55, "CCW"),
    # Left long-boom
    (  1.20, -1.20, 0.55, "CCW"),
    ( -1.20, -1.20, 0.55, "CW"),
    # Front cross-boom (between corners â€” 2 motors offset inward)
    (  1.80,  0.40, 0.55, "CCW"),
    (  1.80, -0.40, 0.55, "CW"),
    # Rear cross-boom
    ( -1.80,  0.40, 0.55, "CW"),
    ( -1.80, -0.40, 0.55, "CCW"),
]
tool = AerospaceMotorPod()
for x, y, z, rot in positions:
    result = tool.execute({
        "motor_model": "U13II_Pro",
        "prop_diameter_in": 22,
        "prop_rotation": rot,
        "location": [x, y, z],
        "name": "MotorPod",
    })
    print(result.message)

# Verify counter-rotation balance: 4 CW + 4 CCW
cw_count = sum(1 for o in bpy.data.objects if o.name.startswith("MotorPod_") and "_Prop" in o.name and o.get("bf_rotation") == "CW")
ccw_count = sum(1 for o in bpy.data.objects if o.name.startswith("MotorPod_") and "_Prop" in o.name and o.get("bf_rotation") == "CCW")
print(f"Counter-rotation balance: {cw_count} CW + {ccw_count} CCW (must be 4 + 4)")
```
Expected: `Counter-rotation balance: 4 CW + 4 CCW (must be 4 + 4)`.

- [ ] **Step 10.3: Visual verify counter-rotation pairs**

Switch to top view (`Numpad 7`). All 8 motor pods should be visible at the corners + cross-boom midpoints of the 2.4Ã—3.6 envelope. Save screenshot:
```
blender/snapshots/chunk2_boom_motors_top.png
```

- [ ] **Step 10.4: Mass readout for chunk 2**

```python
import bpy
from BlenderForge.tools.aerospace import AerospaceMassReadout

bpy.ops.object.select_all(action='DESELECT')
# Select boom frame children + all motor pod children
for o in bpy.data.objects:
    if o.name.startswith("BoomFrame_") or o.name.startswith("MotorPod_"):
        o.select_set(True)

tool = AerospaceMassReadout()
result = tool.execute({"selection": "selected_objects"})
print(result.message)
```
Expected: total_mass_kg roughly 25-32 kg (frame + 8 Ã— ~1.5 kg motors + 8 Ã— ~0.6 kg props + 8 mount plates). If outside Â±20% â€” investigate before commit.

- [ ] **Step 10.5: Save + commit**

```powershell
git -C "(workspace-root)" add blender/OCFlyer-Family.blend blender/snapshots/chunk2_*.png
git -C "(workspace-root)" commit -m "feat(blender): OCFlyer-Lite Bare Chunk 2 â€” boom frame + 8 motor pods (4 CW + 4 CCW, ~28 kg)"
```

---

## Task 11: Modeling Chunk 3 â€” Tandem wings

**Files:**
- Modify: `blender/models/OCFlyer-Family.blend` (add to `14_Wings_Front` + `15_Wings_Rear`)

**Spec target:** 4.1m span Ã— 1.5m chord each, 6 mÂ² total area; NACA 2412; 3Â° dihedral; 2Â° decalage (front +2Â°, rear 0Â°); ~12 kg total.

- [ ] **Step 11.1: Generate shared NACA 2412 airfoil profile**

Switch active collection to `00_Reference` (the airfoil is a shared template; the wing tools reference it by name).
```python
import bpy
from BlenderForge.tools.aerospace import AerospaceAirfoilNaca

tool = AerospaceAirfoilNaca()
result = tool.execute({
    "naca_code": "2412",
    "chord_m": 1.5,
    "resolution": 96,
    "name": "Airfoil_NACA_2412",
})
print(result.message)
```
Expected: `Created NACA-2412 airfoil 'Airfoil_NACA_2412' (chord=1.5m, 191 pts)`.

- [ ] **Step 11.2: Build front wing (positive incidence)**

Switch active collection to `14_Wings_Front`:
```python
import bpy
from BlenderForge.tools.aerospace import AerospaceWingRibStack

tool = AerospaceWingRibStack()
result = tool.execute({
    "airfoil_object": "Airfoil_NACA_2412",
    "span_m": 4.1,
    "rib_count": 9,
    "dihedral_deg": 3.0,
    "incidence_deg": 2.0,
    "taper_ratio": 1.0,
    "skin_thickness_mm": 0.3,
    "name": "WingFront",
    "location": [1.50, 0.0, 1.20],
})
print(result.message)
```
Expected: `Created wing 'WingFront' (span=4.1m, 9 ribs, dihedral=3.0Â°)`.

- [ ] **Step 11.3: Build rear wing (zero incidence â€” yields 2Â° decalage)**

Switch active collection to `15_Wings_Rear`:
```python
import bpy
from BlenderForge.tools.aerospace import AerospaceWingRibStack

tool = AerospaceWingRibStack()
result = tool.execute({
    "airfoil_object": "Airfoil_NACA_2412",
    "span_m": 4.1,
    "rib_count": 9,
    "dihedral_deg": 3.0,
    "incidence_deg": 0.0,
    "taper_ratio": 1.0,
    "skin_thickness_mm": 0.3,
    "name": "WingRear",
    "location": [-1.50, 0.0, 1.20],
})
print(result.message)
```

- [ ] **Step 11.4: Verify dihedral + decalage visibly**

Switch to front view (`Numpad 1`). Both wings should show visible upward tip rise (dihedral). Switch to side view (`Numpad 3`). Front wing should be pitched up 2Â° relative to rear wing (decalage). Capture screenshots:
```
blender/snapshots/chunk3_wings_front_view.png
blender/snapshots/chunk3_wings_side_view.png
```

- [ ] **Step 11.5: Mass readout for chunk 3**

```python
import bpy
from BlenderForge.tools.aerospace import AerospaceMassReadout

bpy.ops.object.select_all(action='DESELECT')
for o in bpy.data.objects:
    if o.name.startswith("WingFront") or o.name.startswith("WingRear"):
        o.select_set(True)

tool = AerospaceMassReadout()
result = tool.execute({"selection": "selected_objects"})
print(result.message)
```
Expected: total_mass_kg roughly 8-14 kg (2 wings Ã— ~5 kg structural + skin). If outside this range â€” investigate before commit.

- [ ] **Step 11.6: Save + commit**

```powershell
git -C "(workspace-root)" add blender/OCFlyer-Family.blend blender/snapshots/chunk3_*.png
git -C "(workspace-root)" commit -m "feat(blender): OCFlyer-Lite Bare Chunk 3 â€” tandem wings NACA 2412 (4.1m span, 3Â° dihedral, 2Â° decalage)"
```

---

## Task 12: Modeling Chunk 4 â€” Pilot cage + canopy

**Files:**
- Modify: `blender/models/OCFlyer-Family.blend` (add to `16_Pilot_Cage` + `17_Canopy`)

**Spec target:** 4130 steel tube cluster cage + CF canopy shell; ~12 kg cage + ~3 kg canopy.

- [ ] **Step 12.1: Build the 4130 steel pilot cage**

Switch active collection to `16_Pilot_Cage`:
```python
import bpy
from BlenderForge.tools.aerospace import AerospaceTubeFrame

# 6-node cage: 4 corners of seat platform + 2 roll-bar uprights
nodes = [
    # Seat platform (1.0m long Ã— 0.6m wide, 0.10m above ground)
    [  0.50,  0.30, 0.10],   # 0: front-right seat corner
    [  0.50, -0.30, 0.10],   # 1: front-left
    [ -0.50, -0.30, 0.10],   # 2: rear-left
    [ -0.50,  0.30, 0.10],   # 3: rear-right
    # Roll-bar uprights (1.0m above seat platform)
    [ -0.50,  0.30, 1.10],   # 4: rear-right top
    [ -0.50, -0.30, 1.10],   # 5: rear-left top
]
edges = [
    # Seat perimeter
    [0, 1, 30, 1.5],
    [1, 2, 30, 1.5],
    [2, 3, 30, 1.5],
    [3, 0, 30, 1.5],
    # Roll-bar uprights
    [3, 4, 30, 1.5],
    [2, 5, 30, 1.5],
    # Roll-bar crossbar
    [4, 5, 30, 1.5],
]
tool = AerospaceTubeFrame()
result = tool.execute({
    "nodes": nodes,
    "edges": edges,
    "joint_style": "welded",
    "material": "4130_steel",
    "name": "PilotCage",
})
print(result.message)
```
Expected: `Created tube frame 'PilotCage' (7 tubes, 6 nodes, 4130_steel)`.

- [ ] **Step 12.2: Build the CF canopy shell**

Switch active collection to `17_Canopy`:
```python
import bpy

# Canopy: half-ellipsoid covering pilot from chest up
bpy.ops.mesh.primitive_uv_sphere_add(radius=1.0, location=(0, 0, 0.80))
canopy = bpy.context.active_object
canopy.name = "Canopy_Shell"
canopy.scale = (0.60, 0.35, 0.50)
bpy.ops.object.transform_apply(scale=True)
canopy["bf_material"] = "CF_composite_cured"
canopy["bf_sheet_thickness_m"] = 0.002  # 2mm CF shell

# Cut off the bottom half (keep only upper canopy)
bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='DESELECT')
bpy.ops.object.mode_set(mode='OBJECT')
# Use bisect plane at z=0.80 to remove lower half
import bmesh
me = canopy.data
bm = bmesh.new()
bm.from_mesh(me)
geom = list(bm.verts) + list(bm.edges) + list(bm.faces)
bmesh.ops.bisect_plane(bm, geom=geom, plane_co=(0, 0, 0.80), plane_no=(0, 0, 1), clear_inner=True)
bm.to_mesh(me)
bm.free()
```

- [ ] **Step 12.3: Mass readout for chunk 4**

```python
import bpy
from BlenderForge.tools.aerospace import AerospaceMassReadout

bpy.ops.object.select_all(action='DESELECT')
for o in bpy.data.objects:
    if o.name.startswith("PilotCage_") or o.name == "Canopy_Shell":
        o.select_set(True)

tool = AerospaceMassReadout()
result = tool.execute({"selection": "selected_objects"})
print(result.message)
```
Expected: roughly 8-17 kg combined (4130 steel cage ~8-12 kg + CF canopy ~2-5 kg).

- [ ] **Step 12.4: Capture screenshot + commit**

Save perspective view to:
```
blender/snapshots/chunk4_cage_canopy_persp.png
```

```powershell
git -C "(workspace-root)" add blender/OCFlyer-Family.blend blender/snapshots/chunk4_*.png
git -C "(workspace-root)" commit -m "feat(blender): OCFlyer-Lite Bare Chunk 4 â€” 4130 steel pilot cage + CF canopy shell (~15 kg)"
```

---

## Task 13: Modeling Chunk 5 â€” Pivot bearing + Phase 1 acceptance gate

**Files:**
- Modify: `blender/models/OCFlyer-Family.blend` (add to `18_Pivot_Bearing`)

**Spec target:** SKF 7210 BECBP angular contact bearing housing (~80mm OD Ã— ~50mm ID), ~2 kg. Final Phase 1 acceptance: full Bare airframe passes Part-103 strict mass-readout with margin.

- [ ] **Step 13.1: Build the pivot bearing housing**

Switch active collection to `18_Pivot_Bearing`:
```python
import bpy

# Outer race housing: cylinder, 100mm OD Ã— 25mm tall (Al housing around 80mm bearing)
bpy.ops.mesh.primitive_cylinder_add(radius=0.050, depth=0.025, location=(0, 0, 0.90))
housing = bpy.context.active_object
housing.name = "PivotBearing_Housing"
housing["bf_material"] = "6061_T6_Al"

# Inner race / pivot axle: cylinder, 50mm OD Ã— 50mm tall (steel axle through housing)
bpy.ops.mesh.primitive_cylinder_add(radius=0.025, depth=0.050, location=(0, 0, 0.90))
axle = bpy.context.active_object
axle.name = "PivotBearing_Axle"
axle["bf_material"] = "4130_steel"  # Hardened steel axle
```

- [ ] **Step 13.2: Run final Phase 1 mass readout â€” all of OCFlyer-Lite Bare**

In Blender console:
```python
import bpy
from BlenderForge.tools.aerospace import AerospaceMassReadout

# Add the non-mesh proxy masses (battery, ESCs, FCC, pilot interface)
# These don't have geometry in Pass 1; they're added via material_overrides
# pattern OR by creating tiny placeholder cubes with bf_mass_override_kg set.

# For Phase 1 acceptance, we create the placeholders as actual objects in the Bare collection
bpy.context.view_layer.active_layer_collection = (
    bpy.context.view_layer.layer_collection.children["10_OCFlyer-Lite-Bare"]
)
placeholders = [
    ("Battery_Pack_8kWh",       10.0, [0, 0, 0.30]),  # 8 kWh @ Molicel P50B 14s4p
    ("ESC_Block",                2.0, [0, 0, 0.50]),
    ("FCC_PX4_Block",            1.5, [0, 0, 0.55]),
    ("Wiring_Harness",           1.5, [0, 0, 0.50]),
    ("Pilot_Interface_Block",    3.0, [0, 0, 0.70]),  # stick + collective + pedals + display
]
for name, mass_kg, loc in placeholders:
    bpy.ops.mesh.primitive_cube_add(size=0.10, location=loc)
    obj = bpy.context.active_object
    obj.name = name
    obj["bf_material"] = "petg_3d_print"  # placeholder material (overridden by mass)
    obj["bf_mass_override_kg"] = mass_kg

# Now run the readout on the entire Bare collection
tool = AerospaceMassReadout()
result = tool.execute({
    "selection": "10_OCFlyer-Lite-Bare",
    "regulation_target": "Part_103_strict",
})
print("\n" + "=" * 70)
print(result.message)
print("=" * 70)
print(f"\nCG (m): {result.data['cg_xyz_m']}")
print(f"MTOW (with 80 kg pilot): {result.data['mtow_kg']} kg")
print(f"\nPer-component breakdown:")
for item in sorted(result.data['per_component_breakdown'], key=lambda x: -x['mass_kg']):
    print(f"  {item['name']:32s}  {item['mass_kg']:>7.2f} kg  ({item['material']})")
```

**Phase 1 acceptance criteria:**
- `regulation_check.pass: True`
- `total_mass_kg` in range [80, 105] (target 89 Â± 5, plus tolerance)
- 4 CW + 4 CCW motor pods present
- CG roughly centered (|cg_x| < 0.5m, |cg_y| < 0.2m)

If `pass: False` (mass exceeds 115 kg) â€” investigate which component is over-mass before locking Phase 1. Common culprits: fuselage CF shell thickness, wing skin area, pilot cage tube OD.

- [ ] **Step 13.3: Final visual verification â€” full airframe screenshots**

In Blender, capture 6 views:
```
blender/snapshots/phase1_complete_top.png
blender/snapshots/phase1_complete_front.png
blender/snapshots/phase1_complete_side_left.png
blender/snapshots/phase1_complete_side_right.png
blender/snapshots/phase1_complete_persp_high.png
blender/snapshots/phase1_complete_with_pilot.png
```

The last shot should include the `Reference_Pilot_80kg` proxy from `00_Reference` for scale verification â€” the pilot should fit inside the cage with reasonable clearance.

- [ ] **Step 13.4: Save + commit Phase 1 closeout**

```powershell
git -C "(workspace-root)" add blender/OCFlyer-Family.blend blender/snapshots/chunk5_*.png blender/snapshots/phase1_*.png
git -C "(workspace-root)" commit -m "feat(blender): OCFlyer-Lite Bare PHASE 1 COMPLETE â€” pivot bearing + proxy mass placeholders + acceptance gate PASS"
```

---

## Self-Review

**1. Spec coverage check:**

| Spec section | Plan task | Coverage |
|---|---|---|
| Â§2.1 motor_pod tool | Task 2 | âœ“ |
| Â§2.2 airfoil_naca tool | Task 3 | âœ“ |
| Â§2.3 wing_rib_stack tool | Task 4 | âœ“ |
| Â§2.4 tube_frame tool | Task 5 | âœ“ |
| Â§2.5 mass_readout tool | Task 6 | âœ“ |
| Â§2.6 register module | Task 7 (step 7.1, 7.6) | âœ“ |
| Â§3 Chunk 1 (fuselage) | Task 9 | âœ“ |
| Â§3 Chunk 2 (boom + motors) | Task 10 | âœ“ |
| Â§3 Chunk 3 (wings) | Task 11 | âœ“ |
| Â§3 Chunk 4 (cage + canopy) | Task 12 | âœ“ |
| Â§3 Chunk 5 (pivot + acceptance) | Task 13 | âœ“ |
| Â§4 collection layout | Task 8 | âœ“ |
| Â§5 material LUT | Task 1 (embedded constants) | âœ“ |
| Â§6 family reuse map | Out of Phase-1 scope (Phase 2/3 specs) | deferred |
| Â§7 out of scope | Out of plan scope | n/a |
| Â§8 open questions | Documented in spec; resolved during execution as encountered | n/a |
| Â§9 references | Linked from plan header | âœ“ |
| Â§10 next steps | This plan IS step 2 of Â§10; step 3 is execution | âœ“ |

**2. Placeholder scan:** Zero "TBD" / "TODO" / "implement later" in the plan. All code blocks are complete and executable. NACA airfoil generator math is the standard 4-digit formula, fully written.

**3. Type consistency check:**
- `MATERIAL_DENSITY` key set is `{6061_T6_Al, 4130_steel, CF_composite_cured, EPS_foam, petg_3d_print}` â€” used consistently in Tasks 2, 4, 5, 6, 9, 10, 11, 12, 13.
- `MOTOR_MASS_KG` keys `{U13II_Pro, MN705S, MAD_M50_X12}` â€” used in Tasks 2 and 10.
- Tool object names `aerospace_motor_pod`, `aerospace_airfoil_naca`, `aerospace_wing_rib_stack`, `aerospace_tube_frame`, `aerospace_mass_readout` â€” used in Tasks 2-6 (definitions) and Tasks 9-13 (usage).
- Collection names `10_OCFlyer-Lite-Bare`, `11_Fuselage_Pod`, etc. â€” defined in Task 8, referenced in Tasks 9-13.
- Method `_resolve_selection` on `AerospaceMassReadout` â€” defined in Task 6, used directly via `tool.execute(...)` in Tasks 9-13.

**4. Ambiguity check:**
- Task 9 boom-tip positions are derived from a 2.4m Ã— 3.6m envelope but the spec says span 2.4m AND length 3.6m. Resolved: x is length (Â±1.80), y is span (Â±1.20). Verified in Task 10's node coordinates.
- Task 10 motor placement: 4 booms Ã— 2 motors per boom = 8 motors. Resolved with explicit position list including CW/CCW assignment.
- Chunk 3 wing locations: front wing at +x, rear at âˆ’x. Resolved in Task 11 with explicit `location` params.

---

## Plan complete

**File:** `docs/plans/blender-implementation.md`
**Tasks:** 14 (Task 0 prerequisites + Tasks 1-13 implementation)
**Total steps:** ~60 bite-sized steps
**Estimated total time:** ~6-10h for skilled developer (~4h aerospace tools, ~2-4h modeling, ~0.5-1h verification)

## Execution Handoff

**Two execution options:**

1. **Subagent-Driven (recommended)** â€” I dispatch a fresh subagent per task, review between tasks, fast iteration. Each subagent gets the task + spec doc + plan + relevant existing files. Good for: catching tool-design issues before they propagate, parallelizing independent tasks (e.g., Tasks 2-6 are nearly independent).

2. **Inline Execution** â€” Execute tasks in this session using executing-plans, batch execution with checkpoints. Good for: keeping all context in one place, faster turn-around per task, easier mid-task pivots.

Which approach?
