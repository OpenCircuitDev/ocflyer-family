"""
Aerospace tools Level-2 smoke tests - manual invoke only.

Do NOT call from discover_tools(); these tests CREATE GEOMETRY. They're meant
to be run from Blender's Python console (or via /bf/tool/code_execute) after
the addon is reloaded.

Usage in Blender Python console:
    from BlenderForge.tools.aerospace_smoke import run_all
    run_all()

Usage via HTTP:
    POST /bf/tool/code_execute
    {"code": "from BlenderForge.tools.aerospace_smoke import run_all; run_all()"}
"""

import bpy
from . import aerospace


def _cleanup(*name_prefixes):
    """Remove all objects whose names start with any of the given prefixes."""
    to_remove = []
    for obj in list(bpy.data.objects):
        for prefix in name_prefixes:
            if obj.name == prefix or obj.name.startswith(prefix + "_"):
                to_remove.append(obj)
                break
    for obj in to_remove:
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
    parent = bpy.data.objects.get("SmokeMotorPod_0")
    children = [o for o in bpy.data.objects if o.name.startswith("SmokeMotorPod_0_")]
    ok = result.success and parent is not None and len(children) == 3
    _cleanup("SmokeMotorPod")
    return ok, result.message


def test_airfoil_naca():
    tool = aerospace.AerospaceAirfoilNaca()
    result = tool.execute({"naca_code": "2412", "chord_m": 1.5, "name": "SmokeAirfoil"})
    obj = bpy.data.objects.get("SmokeAirfoil")
    has_verts = obj is not None and len(obj.data.vertices) >= 60
    _cleanup("SmokeAirfoil")
    return result.success and has_verts, result.message


def test_wing_rib_stack():
    aerospace.AerospaceAirfoilNaca().execute({
        "naca_code": "2412", "chord_m": 1.5, "name": "SmokeWingAirfoil",
    })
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
    has_spar = "SmokeWing_Spar" in bpy.data.objects
    _cleanup("SmokeWingAirfoil", "SmokeWing")
    return result.success and has_ribs and has_skin and has_spar, result.message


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
    # 1 m^3 cube of 6061-T6 Al should weigh 2700 kg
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
    # Expect ~2700 kg, allow +/- 5%
    mass_ok = 2565 <= total <= 2835
    _cleanup("SmokeMassCube")
    return result.success and mass_ok, (
        result.message + " (got " + str(total) + " kg, expected ~2700)"
    )


def run_all():
    """Run all 5 Level-2 smoke tests. Returns True if all pass."""
    tests = [
        ("motor_pod", test_motor_pod),
        ("airfoil_naca", test_airfoil_naca),
        ("wing_rib_stack", test_wing_rib_stack),
        ("tube_frame", test_tube_frame),
        ("mass_readout", test_mass_readout),
    ]
    print("")
    print("[aerospace_smoke] Running 5 Level-2 tests...")
    print("")
    passed = 0
    for name, fn in tests:
        try:
            ok, msg = fn()
            status = "PASS" if ok else "FAIL"
            print("  [" + status + "] " + name + ": " + msg)
            if ok:
                passed += 1
        except Exception as exc:
            print("  [FAIL] " + name + ": exception: " + str(exc))
    print("")
    print("[aerospace_smoke] " + str(passed) + "/" + str(len(tests)) + " tests passed.")
    print("")
    return passed == len(tests)
