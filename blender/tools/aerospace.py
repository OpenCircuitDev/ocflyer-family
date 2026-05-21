"""
BlenderForge Aerospace Tools — parametric primitives for ultralight eVTOL design.

5 tools supporting the OC Open Source Family of aircraft (OCFlyer-Lite, OCRacer,
OCRotator). Authored 2026-05-20 per docs/specs/blender-design.md.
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
# Material density LUT (kg/m^3) — used by aerospace_mass_readout
# ---------------------------------------------------------------------------

MATERIAL_DENSITY = {
    "6061_T6_Al":              2700.0,   # frame tubes, wing spars, motor mount plates
    "4130_steel":              7850.0,   # pilot cage cluster tubes
    "CF_composite_cured":      1600.0,   # cockpit pod hull, canopy structure
    "EPS_foam":                  32.0,   # flotation, hull core
    "petg_3d_print":           1270.0,   # printed bracket joints
}

# Sheet/surface materials measured as kg/m^2 (NOT density) — handled separately
SHEET_DENSITY_KG_PER_M2 = {
    "polyfiber_dacron_covered":  0.18,   # wing skin, body fairings
}

# Motor mass overrides (kg) — looked up by motor_model parameter on motor_pod tool
MOTOR_MASS_KG = {
    "U13II_Pro":  1.50,   # T-Motor U13II Pro KV80 — OCFlyer main motors
    "MN705S":     0.85,   # T-Motor MN705S — DEPOD wing fans, OCRacer Hobby
    "MAD_M50_X12": 1.80,  # MAD M50 X12 — OCRacer Mod
}

# Part-103 regulatory mass caps (kg)
REGULATION_CAP_KG = {
    "Part_103_strict":            115.0,  # empty weight (core), no safety exclusions
    "Part_103_safety_exclusion":  115.0,  # 115 + 31 kg BRS/flotation excluded by claim
    "EAB":                        float("inf"),  # experimental amateur-built, no cap
}


# ---------------------------------------------------------------------------
# NACA 4-digit airfoil profile generator (helper for AerospaceAirfoilNaca)
# ---------------------------------------------------------------------------

def naca_4digit_profile(code, chord=1.0, n_points=64):
    """Return a list of (x, y) tuples tracing a NACA 4-digit airfoil profile.

    code: e.g. '2412' — first digit is max camber %, second is position of max
    camber in tenths, last two are max thickness %.
    chord: chord length in meters.
    n_points: number of points along chord for each surface (upper, lower).

    Returns points in clockwise order starting from trailing edge upper, going
    forward over the top to leading edge, then back along bottom to trailing
    edge — closed loop ready for face creation.
    """
    if len(code) != 4 or not code.isdigit():
        raise ValueError("NACA code must be 4 digits, got '" + code + "'")
    m = int(code[0]) / 100.0          # max camber (fraction of chord)
    p = int(code[1]) / 10.0           # position of max camber
    t = int(code[2:4]) / 100.0        # max thickness (fraction of chord)

    upper, lower = [], []
    for i in range(n_points):
        # Cosine spacing — more points near LE
        beta = math.pi * i / (n_points - 1)
        x = (1.0 - math.cos(beta)) / 2.0  # 0..1

        # Thickness distribution (NACA 4-digit standard formula)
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
    pts = [(pt[0] * chord, pt[1] * chord) for pt in reversed(upper)] \
        + [(pt[0] * chord, pt[1] * chord) for pt in lower[1:]]
    return pts


# ---------------------------------------------------------------------------
# Tool classes
# ---------------------------------------------------------------------------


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

            # Motor body (cylinder dimensions vary by motor_model)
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
            motor["bf_material"] = "6061_T6_Al"
            motor["bf_mass_override_kg"] = MOTOR_MASS_KG[motor_model]

            # Propeller (flat disc)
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
            # 22" CF prop ~0.6 kg, scales ~linearly with diameter
            prop["bf_mass_override_kg"] = 0.6 * (prop_d_in / 22.0)

            # Mount plate (square Al plate)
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
        used = set()
        for o in bpy.data.objects:
            if o.name.startswith(f"{base_name}_"):
                try:
                    used.add(int(o.name.rsplit("_", 1)[1]))
                except (ValueError, IndexError):
                    continue
        i = 0
        while i in used:
            i += 1
        return i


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
                              "Number of ribs across full span (odd -> symmetric)",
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

            # Source airfoil verts (root chord from stored value, fallback 1.0)
            root_chord = airfoil_obj.get("bf_chord_m", 1.0)
            mesh = airfoil_obj.data
            src_verts = [Vector((v.co.x, v.co.y, 0.0)) for v in mesh.vertices]

            # Build ribs across span
            rib_objects = []
            for i in range(rib_count):
                # i=0 is one tip, i=(rib_count-1) is the other; center is at i=(rib_count-1)/2
                center = i / (rib_count - 1)  # 0..1
                signed = (center - 0.5) * 2.0  # -1..+1 from one tip to the other
                y_span = signed * (span / 2.0)
                z_dihedral = abs(signed) * (span / 2.0) * math.sin(dihedral)

                # Taper: chord scales linearly from root (signed=0) to tip
                local_taper = 1.0 - (abs(signed) * (1.0 - taper))
                scale = local_taper

                # Build rib mesh
                rib_mesh = bpy.data.meshes.new(f"{name}_Rib_{i}")
                bm = bmesh.new()
                verts = []
                for v in src_verts:
                    # Apply incidence rotation about Y (pitch the rib up)
                    cx = v.x * math.cos(incidence) - v.z * math.sin(incidence)
                    cz = v.x * math.sin(incidence) + v.z * math.cos(incidence)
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

            # Spar — single edge down centerline at quarter chord
            spar_y0 = -(span / 2.0)
            spar_y1 = span / 2.0
            spar_z = (span / 2.0) * math.sin(dihedral)
            spar_x = root_chord * 0.25  # quarter chord
            spar_mesh = bpy.data.meshes.new(f"{name}_Spar")
            bm = bmesh.new()
            v0 = bm.verts.new((spar_x, spar_y0, spar_z))
            v1 = bm.verts.new((spar_x, spar_y1, spar_z))
            bm.edges.new((v0, v1))
            bm.to_mesh(spar_mesh)
            bm.free()
            spar_obj = bpy.data.objects.new(f"{name}_Spar", spar_mesh)
            spar_obj.parent = parent
            spar_obj["bf_material"] = "6061_T6_Al"
            # Spar mesh is 1D edge (no volume); assign hollow-tube mass override
            # for a realistic 30mm OD x 2mm wall Al tube along the span.
            spar_od_mm = 30.0
            spar_wall_mm = 2.0
            outer_r = spar_od_mm / 2.0
            inner_r = max(0.0, (spar_od_mm - 2 * spar_wall_mm) / 2.0)
            spar_cs_m2 = math.pi * ((outer_r * outer_r) - (inner_r * inner_r)) / 1e6
            spar_obj["bf_mass_override_kg"] = spar_cs_m2 * span * MATERIAL_DENSITY["6061_T6_Al"]
            spar_obj["bf_od_mm"] = spar_od_mm
            spar_obj["bf_wall_mm"] = spar_wall_mm
            bpy.context.collection.objects.link(spar_obj)

            # Each rib is a flat 2D face (volume=0); assign sheet-equivalent mass for
            # a 25mm tall x 3mm Al rib cutout (rough OMA approximation).
            for rib_obj in rib_objects:
                rib_area_m2 = sum(p.area for p in rib_obj.data.polygons)
                # Approx rib as 3mm thick Al sheet
                rib_obj["bf_mass_override_kg"] = rib_area_m2 * 0.003 * MATERIAL_DENSITY["6061_T6_Al"]

            # Skin — bridge consecutive rib edge loops
            skin_mesh = bpy.data.meshes.new(f"{name}_Skin")
            bm = bmesh.new()
            ring_verts = []
            for rib_obj in rib_objects:
                rib_v = [bm.verts.new(rib_obj.matrix_world @ v.co) for v in rib_obj.data.vertices]
                ring_verts.append(rib_v)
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
                f"Created wing '{name}' (span={span}m, {rib_count} ribs, dihedral={math.degrees(dihedral):.1f} deg)",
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


class AerospaceTubeFrame(BlenderForgeTool):
    """Build a tube space-frame from a node graph (points + edges)."""

    def get_info(self):
        return {
            "name": "aerospace_tube_frame",
            "description": (
                "Build an aluminum or 4130-steel tube space-frame from a node graph. "
                "Each node is an [x,y,z] intersection point; each edge connects two "
                "nodes with a given OD/wall. Cluster joints (N>=3 tubes meeting) are "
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
                bpy.ops.mesh.primitive_cylinder_add(
                    radius=radius_outer, depth=length, vertices=12,
                )
                tube = bpy.context.active_object
                tube.name = f"{name}_Tube_{i}"
                midpoint = (a + b) / 2.0
                tube.location = midpoint
                direction = (b - a).normalized()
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
                outer_r = od_mm / 2.0
                inner_r = max(0.0, (od_mm - 2 * wall_mm) / 2.0)
                cross_section_m2 = math.pi * ((outer_r * outer_r) - (inner_r * inner_r)) / 1e6
                tube["bf_cross_section_m2"] = cross_section_m2
                # Tube mesh is a solid cylinder; override mass with hollow-tube volume x density.
                tube_volume_m3 = cross_section_m2 * length
                tube["bf_mass_override_kg"] = tube_volume_m3 * MATERIAL_DENSITY[material]
                tube_objects.append(tube)

            # Joint markers at N>=3 nodes
            joint_count = 0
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
                    joint_count += 1

            return ToolResult.ok(
                f"Created tube frame '{name}' ({len(tube_objects)} tubes, {len(nodes)} nodes, {joint_count} joints, {material})",
                data={
                    "parent": parent.name,
                    "tube_count": len(tube_objects),
                    "node_count": len(nodes),
                    "joint_count": joint_count,
                    "material": material,
                    "joint_style": joint_style,
                },
            )
        except Exception as exc:
            return ToolResult.error(f"Failed to build tube frame: {exc}")


class AerospaceMassReadout(BlenderForgeTool):
    """Compute total mass + center-of-gravity for selected objects; check Part-103."""

    def get_info(self):
        return {
            "name": "aerospace_mass_readout",
            "description": (
                "Sum mass x CG for selected objects using material density LUT + "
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
            "annotations": ToolAnnotations.reading(),
            "product_code": "BLDR",
            "family": "BlenderForge",
            "tier": "base",
        }

    def execute(self, params):
        selection = self.get_optional_string(params, "selection", "active_collection")
        overrides = params.get("material_overrides", {}) or {}
        if not isinstance(overrides, dict):
            return ToolResult.error("material_overrides must be an object/dict")

        reg = self.get_optional_string(params, "regulation_target", "Part_103_strict")
        if reg not in REGULATION_CAP_KG:
            return ToolResult.error(
                f"Unknown regulation_target '{reg}'. Must be one of: {list(REGULATION_CAP_KG)}"
            )

        pilot_kg = self.get_optional_float(params, "include_pilot_kg", 80.0)

        objects = self._resolve_selection(selection)
        if objects is None:
            return ToolResult.error(f"Could not resolve selection '{selection}'")

        total_mass = 0.0
        cg_weighted = Vector((0.0, 0.0, 0.0))
        breakdown = []

        for obj in objects:
            if obj.type != 'MESH':
                continue

            mat = overrides.get(obj.name) or obj.get("bf_material") or "6061_T6_Al"

            # Mass: prefer explicit override, then sheet-density-per-m2, then
            # (solid material + bf_sheet_thickness_m) treated as shell, else density x volume.
            mass = obj.get("bf_mass_override_kg")
            volume_m3 = None
            if mass is None:
                sheet_thickness = obj.get("bf_sheet_thickness_m")
                if mat in SHEET_DENSITY_KG_PER_M2:
                    surface_area = self._mesh_surface_area(obj)
                    mass = surface_area * SHEET_DENSITY_KG_PER_M2[mat]
                elif mat in MATERIAL_DENSITY and sheet_thickness:
                    # Shell: surface area x thickness x density
                    surface_area = self._mesh_surface_area(obj)
                    mass = surface_area * float(sheet_thickness) * MATERIAL_DENSITY[mat]
                elif mat in MATERIAL_DENSITY:
                    volume_m3 = self._mesh_volume(obj)
                    mass = volume_m3 * MATERIAL_DENSITY[mat]
                else:
                    mass = 0.0
            else:
                mass = float(mass)

            cg_world = obj.matrix_world.translation
            cg_weighted += cg_world * mass
            total_mass += mass

            breakdown.append({
                "name": obj.name,
                "mass_kg": round(mass, 3),
                "material": mat,
                "volume_m3": round(volume_m3, 6) if volume_m3 is not None else None,
            })

        cg = (cg_weighted / total_mass) if total_mass > 0 else Vector((0, 0, 0))

        cap = REGULATION_CAP_KG[reg]
        cap_inf = cap == float("inf")
        margin = (cap - total_mass) if not cap_inf else None
        passes = total_mass <= cap

        return ToolResult.ok(
            f"Mass readout: {total_mass:.2f} kg ({len(breakdown)} objects), "
            f"{reg}: {'PASS' if passes else 'FAIL'} "
            f"(cap={'EAB-no-cap' if cap_inf else f'{cap} kg'}, margin={'n/a' if cap_inf else f'{margin:.2f} kg'})",
            data={
                "total_mass_kg": round(total_mass, 3),
                "cg_xyz_m": [round(c, 4) for c in cg],
                "per_component_breakdown": breakdown,
                "regulation_check": {
                    "target": reg,
                    "cap_kg": None if cap_inf else cap,
                    "current_kg": round(total_mass, 3),
                    "margin_kg": None if cap_inf else round(margin, 3),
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
        col = bpy.data.collections.get(spec)
        return list(col.all_objects) if col else None

    @staticmethod
    def _mesh_volume(obj):
        """Compute mesh volume in m^3 (signed bmesh.calc_volume, absolute)."""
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


class AerospaceReferenceImport(BlenderForgeTool):
    """Append objects from a reference .blend file into the current scene."""

    def get_info(self):
        return {
            "name": "aerospace_reference_import",
            "description": (
                "Append named objects from a reference .blend file into a target "
                "collection in the current scene. Used to bring third-party aircraft "
                "reference geometry into 00_Reference for measurement and silhouette matching."
            ),
            "category": "Aerospace",
            "parameters": [
                ToolParameter("filepath", "string",
                              "Absolute path to the source .blend file",
                              required=True),
                ToolParameter("object_names", "array",
                              "Array of object names to import from the source file",
                              required=True),
                ToolParameter("target_collection", "string",
                              "Collection in the current scene to receive the imports",
                              default="00_Reference"),
                ToolParameter("name_prefix", "string",
                              "Prefix prepended to imported object names (avoids collisions)",
                              default="REF_"),
                ToolParameter("hide_after_import", "boolean",
                              "Hide imported objects in the viewport (reduces clutter while keeping them queryable)",
                              default=False),
            ],
            "annotations": ToolAnnotations.modifying(),
            "product_code": "BLDR",
            "family": "BlenderForge",
            "tier": "base",
        }

    def execute(self, params):
        filepath, err = self.get_required_string(params, "filepath")
        if err:
            return err
        import os
        if not os.path.exists(filepath):
            return ToolResult.error(f"Reference file not found: {filepath}")

        names = params.get("object_names")
        if not names or not isinstance(names, list):
            return ToolResult.error("object_names must be a non-empty array")
        names = [str(n) for n in names]

        target_col_name = self.get_optional_string(params, "target_collection", "00_Reference")
        target_col = bpy.data.collections.get(target_col_name)
        if target_col is None:
            return ToolResult.error(f"Target collection '{target_col_name}' not found")

        prefix = self.get_optional_string(params, "name_prefix", "REF_")
        hide = bool(params.get("hide_after_import", False))

        # Pre-import: snapshot existing object names so we can detect new arrivals
        names_before = set(bpy.data.objects.keys())

        try:
            with bpy.data.libraries.load(filepath, link=False, assets_only=False) as (data_from, data_to):
                available = list(data_from.objects)
                missing = [n for n in names if n not in available]
                if missing:
                    return ToolResult.error(
                        f"Object(s) not found in {os.path.basename(filepath)}: {missing}. "
                        f"Available: first 10 of {len(available)}: {available[:10]}"
                    )
                data_to.objects = [n for n in names]
        except Exception as exc:
            return ToolResult.error(f"Failed to load library: {exc}")

        # Post-import: find newly-added objects, move them to target collection, rename with prefix
        imported = []
        for obj_name in bpy.data.objects.keys():
            if obj_name in names_before:
                continue
            obj = bpy.data.objects[obj_name]
            # Move to target collection
            for col in list(obj.users_collection):
                col.objects.unlink(obj)
            target_col.objects.link(obj)
            # Rename with prefix (only if it doesn't already have it)
            if not obj.name.startswith(prefix):
                obj.name = prefix + obj.name
            if hide:
                obj.hide_viewport = True
                obj.hide_render = True
            imported.append(obj.name)

        return ToolResult.ok(
            f"Imported {len(imported)} object(s) from {os.path.basename(filepath)} into '{target_col_name}'",
            data={
                "source_file": filepath,
                "target_collection": target_col_name,
                "imported_objects": imported,
                "imported_count": len(imported),
                "name_prefix": prefix,
                "hidden": hide,
            },
        )


class AerospaceFuselageLofted(BlenderForgeTool):
    """Loft a fuselage shell from N elliptical cross-section profiles."""

    def get_info(self):
        return {
            "name": "aerospace_fuselage_lofted",
            "description": (
                "Build a lofted fuselage shell from N elliptical cross-section profiles. "
                "Each section is defined by [longitudinal_pos, half_width_y, half_height_z]. "
                "Optionally generates bulkheads (rings at each section) + longerons (longitudinal "
                "tube members at top/bottom/sides). Material defaults to CF composite (shell)."
            ),
            "category": "Aerospace",
            "parameters": [
                ToolParameter("cross_sections", "array",
                              "Array of [longitudinal_x, half_width_y, half_height_z] triples in meters, "
                              "ordered nose-to-tail",
                              required=True),
                ToolParameter("n_circumference", "number",
                              "Vertices per cross-section (8-32, controls smoothness)",
                              default=16),
                ToolParameter("material", "string",
                              "Shell material (default CF_composite_cured)",
                              default="CF_composite_cured"),
                ToolParameter("shell_thickness_mm", "number",
                              "Shell thickness in mm (drives mass)",
                              default=2.0),
                ToolParameter("with_bulkheads", "boolean",
                              "Generate a ring bulkhead at each cross-section",
                              default=True),
                ToolParameter("with_longerons", "boolean",
                              "Generate 4 longitudinal tube longerons (top/bottom/left/right)",
                              default=True),
                ToolParameter("longeron_od_mm", "number",
                              "Longeron tube outer diameter in mm",
                              default=25.0),
                ToolParameter("longeron_wall_mm", "number",
                              "Longeron tube wall thickness in mm",
                              default=1.5),
                ToolParameter("location", "array",
                              "World location offset [x, y, z] in meters",
                              default=[0.0, 0.0, 0.0]),
                ToolParameter("name", "string",
                              "Object name prefix",
                              default="Fuselage"),
            ],
            "annotations": ToolAnnotations.modifying(),
            "product_code": "BLDR",
            "family": "BlenderForge",
            "tier": "base",
        }

    def execute(self, params):
        sections_raw = params.get("cross_sections")
        if not sections_raw or len(sections_raw) < 2:
            return ToolResult.error("cross_sections must have at least 2 entries (nose + tail)")

        try:
            sections = [(float(s[0]), float(s[1]), float(s[2])) for s in sections_raw]
        except Exception as exc:
            return ToolResult.error(f"cross_sections must be [x, half_y, half_z] triples: {exc}")

        n_circ = max(8, min(int(self.get_optional_float(params, "n_circumference", 16)), 32))
        material = self.get_optional_string(params, "material", "CF_composite_cured")
        if material not in MATERIAL_DENSITY:
            return ToolResult.error(f"Unknown material '{material}'")
        shell_mm = self.get_optional_float(params, "shell_thickness_mm", 2.0)
        with_bulkheads = bool(params.get("with_bulkheads", True))
        with_longerons = bool(params.get("with_longerons", True))
        longeron_od = self.get_optional_float(params, "longeron_od_mm", 25.0)
        longeron_wall = self.get_optional_float(params, "longeron_wall_mm", 1.5)
        loc_param = params.get("location", [0.0, 0.0, 0.0])
        offset = Vector([float(c) for c in loc_param])
        name = self.get_optional_string(params, "name", "Fuselage")

        try:
            parent = bpy.data.objects.new(name, None)
            parent.empty_display_type = 'PLAIN_AXES'
            parent.empty_display_size = 0.3
            parent.location = offset
            bpy.context.collection.objects.link(parent)

            # Build a list of ring vertices: one ring per cross-section
            rings = []  # list of list-of-Vector
            for (x, hy, hz) in sections:
                ring = []
                for i in range(n_circ):
                    theta = 2 * math.pi * i / n_circ
                    y = hy * math.cos(theta)
                    z = hz * math.sin(theta)
                    ring.append(Vector((x, y, z)))
                rings.append(ring)

            # Skin: bridge consecutive rings with quads
            skin_mesh = bpy.data.meshes.new(f"{name}_Skin")
            bm = bmesh.new()
            ring_verts = [[bm.verts.new(v) for v in ring] for ring in rings]
            # Quads between adjacent rings
            for r in range(len(ring_verts) - 1):
                a, b = ring_verts[r], ring_verts[r + 1]
                for i in range(n_circ):
                    j = (i + 1) % n_circ
                    bm.faces.new([a[i], a[j], b[j], b[i]])
            # Cap nose (first ring) and tail (last ring) as ngon
            bm.faces.new(list(reversed(ring_verts[0])))  # nose cap (reversed for outward normal)
            bm.faces.new(ring_verts[-1])                  # tail cap
            bm.to_mesh(skin_mesh)
            bm.free()

            skin_obj = bpy.data.objects.new(f"{name}_Skin", skin_mesh)
            skin_obj.parent = parent
            skin_obj["bf_material"] = material
            skin_obj["bf_sheet_thickness_m"] = shell_mm / 1000.0
            bpy.context.collection.objects.link(skin_obj)

            # Bulkheads: a closed-loop edge ring at each section, modeled as a separate object
            bulkhead_count = 0
            if with_bulkheads:
                for r, ring in enumerate(rings):
                    bk_mesh = bpy.data.meshes.new(f"{name}_Bulkhead_{r}")
                    bm = bmesh.new()
                    verts = [bm.verts.new(v) for v in ring]
                    bm.faces.new(verts)
                    bm.to_mesh(bk_mesh)
                    bm.free()
                    bk_obj = bpy.data.objects.new(f"{name}_Bulkhead_{r}", bk_mesh)
                    bk_obj.parent = parent
                    bk_obj["bf_material"] = "6061_T6_Al"
                    # Approximate bulkhead as a 3mm Al disk: ring area * 0.003 * 2700
                    ring_area = math.pi * sections[r][1] * sections[r][2]
                    bk_obj["bf_mass_override_kg"] = ring_area * 0.003 * MATERIAL_DENSITY["6061_T6_Al"]
                    bpy.context.collection.objects.link(bk_obj)
                    bulkhead_count += 1

            # Longerons: 4 tubes running through the top/bottom/left/right of each ring
            longeron_count = 0
            if with_longerons:
                # Indices in each ring for top (90 deg), right (0 deg), bottom (270 deg), left (180 deg)
                # Theta starts at 0 and increases counterclockwise; so:
                # i=0 -> theta=0 (y=hy, z=0) = right
                # i=n/4 -> theta=pi/2 (y=0, z=hz) = top
                # i=n/2 -> theta=pi (y=-hy, z=0) = left
                # i=3n/4 -> theta=3pi/2 (y=0, z=-hz) = bottom
                key_indices = {
                    "Top":    n_circ // 4,
                    "Right":  0,
                    "Bottom": (3 * n_circ) // 4,
                    "Left":   n_circ // 2,
                }
                outer_r = longeron_od / 2.0
                inner_r = max(0.0, (longeron_od - 2 * longeron_wall) / 2.0)
                cross_section_m2 = math.pi * ((outer_r * outer_r) - (inner_r * inner_r)) / 1e6
                for label, idx in key_indices.items():
                    # Build a polyline through ring[r][idx] for all r
                    lo_mesh = bpy.data.meshes.new(f"{name}_Longeron_{label}")
                    bm = bmesh.new()
                    pts = [bm.verts.new(rings[r][idx]) for r in range(len(rings))]
                    for k in range(len(pts) - 1):
                        bm.edges.new([pts[k], pts[k + 1]])
                    bm.to_mesh(lo_mesh)
                    bm.free()
                    lo_obj = bpy.data.objects.new(f"{name}_Longeron_{label}", lo_mesh)
                    lo_obj.parent = parent
                    lo_obj["bf_material"] = "6061_T6_Al"
                    # Mass: total polyline length * cross-section * density
                    total_length = sum(
                        (rings[r + 1][idx] - rings[r][idx]).length
                        for r in range(len(rings) - 1)
                    )
                    lo_obj["bf_mass_override_kg"] = total_length * cross_section_m2 * MATERIAL_DENSITY["6061_T6_Al"]
                    lo_obj["bf_od_mm"] = longeron_od
                    lo_obj["bf_wall_mm"] = longeron_wall
                    lo_obj["bf_length_m"] = total_length
                    bpy.context.collection.objects.link(lo_obj)
                    longeron_count += 1

            return ToolResult.ok(
                f"Created fuselage '{name}' (skin + {bulkhead_count} bulkheads + {longeron_count} longerons)",
                data={
                    "parent": parent.name,
                    "skin_object": skin_obj.name,
                    "section_count": len(sections),
                    "bulkhead_count": bulkhead_count,
                    "longeron_count": longeron_count,
                    "material": material,
                    "shell_thickness_mm": shell_mm,
                },
            )
        except Exception as exc:
            return ToolResult.error(f"Failed to build lofted fuselage: {exc}")


class AerospaceWingStructural(BlenderForgeTool):
    """Wing with full structural members: 3D ribs + tube spar + leading + trailing edges + skin."""

    def get_info(self):
        return {
            "name": "aerospace_wing_structural",
            "description": (
                "Build a wing with proper structural members: 3D-extruded ribs (3mm Al), "
                "main spar as a real tube cylinder, leading-edge tube, trailing-edge tube, "
                "+ Polyfiber Dacron skin. Use after aerospace_airfoil_naca to generate the profile mesh."
            ),
            "category": "Aerospace",
            "parameters": [
                ToolParameter("airfoil_object", "string",
                              "Name of an existing airfoil mesh (from aerospace_airfoil_naca)",
                              required=True),
                ToolParameter("span_m", "number",
                              "Wing span in meters (tip to tip)",
                              default=4.1),
                ToolParameter("rib_count", "number",
                              "Number of ribs across full span (odd -> symmetric)",
                              default=9),
                ToolParameter("rib_thickness_mm", "number",
                              "Thickness of each extruded 3D rib in mm",
                              default=3.0),
                ToolParameter("dihedral_deg", "number",
                              "Dihedral angle in degrees",
                              default=3.0),
                ToolParameter("incidence_deg", "number",
                              "Angle-of-incidence at root in degrees",
                              default=0.0),
                ToolParameter("taper_ratio", "number",
                              "Tip chord / root chord",
                              default=1.0),
                ToolParameter("spar_od_mm", "number",
                              "Main spar tube outer diameter in mm",
                              default=40.0),
                ToolParameter("spar_wall_mm", "number",
                              "Main spar tube wall thickness in mm",
                              default=2.0),
                ToolParameter("le_od_mm", "number",
                              "Leading-edge tube outer diameter in mm",
                              default=20.0),
                ToolParameter("le_wall_mm", "number",
                              "Leading-edge tube wall thickness in mm",
                              default=1.0),
                ToolParameter("te_od_mm", "number",
                              "Trailing-edge tube outer diameter in mm",
                              default=15.0),
                ToolParameter("te_wall_mm", "number",
                              "Trailing-edge tube wall thickness in mm",
                              default=1.0),
                ToolParameter("skin_thickness_mm", "number",
                              "Polyfiber Dacron skin thickness in mm (typical 0.2-0.5)",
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
            return ToolResult.error(f"Airfoil '{airfoil_name}' not found")

        span = self.get_optional_float(params, "span_m", 4.1)
        rib_count = max(3, int(self.get_optional_float(params, "rib_count", 9)))
        rib_thick = self.get_optional_float(params, "rib_thickness_mm", 3.0) / 1000.0
        dihedral = math.radians(self.get_optional_float(params, "dihedral_deg", 3.0))
        incidence = math.radians(self.get_optional_float(params, "incidence_deg", 0.0))
        taper = self.get_optional_float(params, "taper_ratio", 1.0)
        spar_od = self.get_optional_float(params, "spar_od_mm", 40.0)
        spar_wall = self.get_optional_float(params, "spar_wall_mm", 2.0)
        le_od = self.get_optional_float(params, "le_od_mm", 20.0)
        le_wall = self.get_optional_float(params, "le_wall_mm", 1.0)
        te_od = self.get_optional_float(params, "te_od_mm", 15.0)
        te_wall = self.get_optional_float(params, "te_wall_mm", 1.0)
        skin_mm = self.get_optional_float(params, "skin_thickness_mm", 0.3)
        name = self.get_optional_string(params, "name", "Wing")
        loc = Vector([float(c) for c in params.get("location", [0.0, 0.0, 0.0])])

        try:
            parent = bpy.data.objects.new(name, None)
            parent.empty_display_type = 'PLAIN_AXES'
            parent.empty_display_size = 0.2
            parent.location = loc
            bpy.context.collection.objects.link(parent)

            root_chord = airfoil_obj.get("bf_chord_m", 1.0)
            src_verts = [Vector((v.co.x, v.co.y, 0.0)) for v in airfoil_obj.data.vertices]

            def _transform_rib(idx_signed_taper):
                """Return the 3D positions of the airfoil verts at the given spanwise position."""
                signed, scale = idx_signed_taper
                y_span = signed * (span / 2.0)
                z_dihedral = abs(signed) * (span / 2.0) * math.sin(dihedral)
                out = []
                for v in src_verts:
                    cx = v.x * math.cos(incidence) - v.z * math.sin(incidence)
                    cz = v.x * math.sin(incidence) + v.z * math.cos(incidence)
                    out.append(Vector((cx * scale, y_span, cz * scale + z_dihedral)))
                return out

            # Build ribs as 3D extruded objects (each rib is a thin Al slab)
            rib_objects = []
            for i in range(rib_count):
                center = i / (rib_count - 1)
                signed = (center - 0.5) * 2.0
                local_taper = 1.0 - (abs(signed) * (1.0 - taper))
                ring = _transform_rib((signed, local_taper))

                # Build a 3D rib: original face + extruded face along +Y by rib_thick
                # Place the rib so its center is at the spanwise position
                half_t = rib_thick / 2.0
                # Shift ring1 by -half_t along Y, ring2 by +half_t along Y
                ring_a = [Vector((v.x, v.y - half_t, v.z)) for v in ring]
                ring_b = [Vector((v.x, v.y + half_t, v.z)) for v in ring]

                rib_mesh = bpy.data.meshes.new(f"{name}_Rib_{i}")
                bm = bmesh.new()
                va = [bm.verts.new(v) for v in ring_a]
                vb = [bm.verts.new(v) for v in ring_b]
                bm.faces.new(va)  # front face
                bm.faces.new(list(reversed(vb)))  # back face (reversed for outward normal)
                # Bridge the two rings to form the side walls
                n = len(va)
                for j in range(n - 1):
                    bm.faces.new([va[j], va[j + 1], vb[j + 1], vb[j]])
                # Close the loop (back to start)
                bm.faces.new([va[n - 1], va[0], vb[0], vb[n - 1]])
                bm.to_mesh(rib_mesh)
                bm.free()

                rib_obj = bpy.data.objects.new(f"{name}_Rib_{i}", rib_mesh)
                rib_obj.parent = parent
                rib_obj["bf_material"] = "6061_T6_Al"
                bpy.context.collection.objects.link(rib_obj)
                rib_objects.append((rib_obj, ring))

            # Main spar as real tube cylinder at quarter chord
            spar_x_root = root_chord * 0.25
            outer_r = spar_od / 2000.0
            inner_r = max(0.0, (spar_od - 2 * spar_wall) / 2000.0)
            cross_section_m2 = math.pi * ((outer_r * outer_r) - (inner_r * inner_r))
            # The spar runs along Y, sloped upward in Z by the dihedral
            # Endpoints: at signed=-1 (tip) and signed=+1 (tip)
            spar_a = Vector((spar_x_root, -(span / 2.0), (span / 2.0) * math.sin(dihedral)))
            spar_b = Vector((spar_x_root,  (span / 2.0), (span / 2.0) * math.sin(dihedral)))
            spar_obj = self._make_tube(f"{name}_Spar", spar_a, spar_b, outer_r * 1000.0, cross_section_m2, MATERIAL_DENSITY["6061_T6_Al"])
            spar_obj.parent = parent
            spar_obj["bf_material"] = "6061_T6_Al"
            spar_obj["bf_od_mm"] = spar_od
            spar_obj["bf_wall_mm"] = spar_wall
            # NOTE: primitive_cylinder_add inside _make_tube already linked the cylinder
            # to the active collection — no explicit link() needed.

            # Leading-edge tube: runs along leading edge (x=0 in airfoil coords) of each rib
            le_outer_r = le_od / 2000.0
            le_inner_r = max(0.0, (le_od - 2 * le_wall) / 2000.0)
            le_cs = math.pi * ((le_outer_r * le_outer_r) - (le_inner_r * le_inner_r))
            # The LE is at x=0 (leading edge); follow the dihedral
            le_a = Vector((0.0, -(span / 2.0), (span / 2.0) * math.sin(dihedral)))
            le_b = Vector((0.0,  (span / 2.0), (span / 2.0) * math.sin(dihedral)))
            le_obj = self._make_tube(f"{name}_LeadingEdge", le_a, le_b, le_outer_r * 1000.0, le_cs, MATERIAL_DENSITY["6061_T6_Al"])
            le_obj.parent = parent
            le_obj["bf_material"] = "6061_T6_Al"
            le_obj["bf_od_mm"] = le_od
            le_obj["bf_wall_mm"] = le_wall

            # Trailing-edge tube
            te_outer_r = te_od / 2000.0
            te_inner_r = max(0.0, (te_od - 2 * te_wall) / 2000.0)
            te_cs = math.pi * ((te_outer_r * te_outer_r) - (te_inner_r * te_inner_r))
            te_a = Vector((root_chord, -(span / 2.0), (span / 2.0) * math.sin(dihedral)))
            te_b = Vector((root_chord,  (span / 2.0), (span / 2.0) * math.sin(dihedral)))
            te_obj = self._make_tube(f"{name}_TrailingEdge", te_a, te_b, te_outer_r * 1000.0, te_cs, MATERIAL_DENSITY["6061_T6_Al"])
            te_obj.parent = parent
            te_obj["bf_material"] = "6061_T6_Al"
            te_obj["bf_od_mm"] = te_od
            te_obj["bf_wall_mm"] = te_wall

            # Skin: bridge consecutive rib outer faces (use ring_a from each rib for the bridging)
            skin_mesh = bpy.data.meshes.new(f"{name}_Skin")
            bm = bmesh.new()
            ring_verts_for_skin = []
            for rib_obj, ring in rib_objects:
                # Use the front face of each rib (ring at -half_t in Y)
                half_t = rib_thick / 2.0
                rv = [bm.verts.new(Vector((v.x, v.y - half_t, v.z))) for v in ring]
                ring_verts_for_skin.append(rv)
            # Closed-loop bridging so trailing edge is manifold (see Wing v2 fix 2026-05-21).
            for i in range(len(ring_verts_for_skin) - 1):
                a, b = ring_verts_for_skin[i], ring_verts_for_skin[i + 1]
                n = min(len(a), len(b))
                for j in range(n):
                    nj = (j + 1) % n
                    bm.faces.new([a[j], a[nj], b[nj], b[j]])
            bm.to_mesh(skin_mesh)
            bm.free()
            skin_obj = bpy.data.objects.new(f"{name}_Skin", skin_mesh)
            skin_obj.parent = parent
            skin_obj["bf_material"] = "polyfiber_dacron_covered"
            skin_obj["bf_sheet_thickness_m"] = skin_mm / 1000.0
            bpy.context.collection.objects.link(skin_obj)

            return ToolResult.ok(
                f"Created structural wing '{name}' (span={span}m, {rib_count} 3D ribs + spar + LE + TE + skin)",
                data={
                    "parent": parent.name,
                    "rib_count": rib_count,
                    "span_m": span,
                    "root_chord_m": root_chord,
                    "skin_object": skin_obj.name,
                    "spar_object": spar_obj.name,
                    "leading_edge_object": le_obj.name,
                    "trailing_edge_object": te_obj.name,
                },
            )
        except Exception as exc:
            return ToolResult.error(f"Failed to build structural wing: {exc}")

    @staticmethod
    def _make_tube(name, a, b, od_mm, cross_section_m2, density):
        """Build a cylinder tube from point a to point b, with mass override based on hollow cross-section."""
        length = (b - a).length
        bpy.ops.mesh.primitive_cylinder_add(radius=od_mm / 2000.0, depth=length, vertices=12)
        tube = bpy.context.view_layer.objects.active
        tube.name = name
        midpoint = (a + b) / 2.0
        tube.location = midpoint
        direction = (b - a).normalized()
        z_axis = Vector((0, 0, 1))
        if direction != z_axis and direction != -z_axis:
            rot_axis = z_axis.cross(direction)
            rot_angle = z_axis.angle(direction)
            tube.rotation_mode = 'AXIS_ANGLE'
            tube.rotation_axis_angle = (rot_angle, *rot_axis.normalized())
        elif direction == -z_axis:
            tube.rotation_mode = 'AXIS_ANGLE'
            tube.rotation_axis_angle = (math.pi, 1, 0, 0)
        # Mass via hollow tube override
        tube["bf_mass_override_kg"] = cross_section_m2 * length * density
        tube["bf_length_m"] = length
        return tube


def register_tools(registry):
    """Register aerospace tools with the BlenderForge tool registry."""
    registry.register(AerospaceMotorPod())
    registry.register(AerospaceAirfoilNaca())
    registry.register(AerospaceWingRibStack())
    registry.register(AerospaceTubeFrame())
    registry.register(AerospaceMassReadout())
    registry.register(AerospaceReferenceImport())
    registry.register(AerospaceFuselageLofted())
    registry.register(AerospaceWingStructural())
