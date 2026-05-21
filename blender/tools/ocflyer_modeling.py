"""
OCFlyer-Lite Bare modeling pipeline (Phase 1, Tasks 8-13 from the spec
2026-05-20-ocflyer-family-blender-design.md).

Each function is one modeling chunk: init_scene -> chunk 1..5 -> acceptance gate.
Designed to be invoked via HTTP from BFServer's code_execute tool, one chunk
at a time, with mass-readout verification between each.

Usage:
    from BlenderForge.tools.ocflyer_modeling import init_scene, build_chunk1_fuselage
    init_scene(r'C:/path/to/backup.blend', r'C:/path/to/OCFlyer-Family.blend')
    build_chunk1_fuselage()
    ...
"""

import math

import bpy
from mathutils import Vector

from . import aerospace


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _safe_save():
    """Save the .blend file, tolerating version-backup failures.

    Blender's save_mainfile creates .blend1/.blend2 version backups by default.
    During rapid programmatic save cycles these can hit file-lock contention and
    raise RuntimeError("Version backup failed") even though the main save succeeded.
    We swallow that specific error since the file is correctly written.
    """
    try:
        bpy.ops.wm.save_mainfile()
    except RuntimeError as exc:
        msg = str(exc).lower()
        if "version backup" in msg or "saved with @" in msg:
            return  # Main file is written; backup-only failure is non-fatal.
        raise


def _activate_collection(name):
    """Make the given collection the active one (new objects link here)."""
    vlc = bpy.context.view_layer.layer_collection

    def _find(layer_col):
        if layer_col.name == name:
            return layer_col
        for child in layer_col.children:
            r = _find(child)
            if r is not None:
                return r
        return None

    target = _find(vlc)
    if target is None:
        raise RuntimeError("Collection '" + name + "' not found in view layer")
    bpy.context.view_layer.active_layer_collection = target


# ---------------------------------------------------------------------------
# Task 8: Initialize scene
# ---------------------------------------------------------------------------

def init_scene(backup_path, save_path):
    """Save current state to backup_path (IL5), purge orphans, start fresh,
    create the 5+8 collection hierarchy, add pilot reference, save as save_path.
    """
    bpy.ops.wm.save_as_mainfile(filepath=backup_path, copy=True)
    bpy.ops.outliner.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)
    bpy.ops.wm.read_homefile(use_empty=True)

    scene = bpy.context.scene
    scene.unit_settings.system = 'METRIC'
    scene.unit_settings.length_unit = 'METERS'
    scene.unit_settings.mass_unit = 'KILOGRAMS'

    top = [
        '00_Reference',
        '10_OCFlyer-Lite-Bare',
        '20_OCFlyer-Lite-Standard',
        '30_OCRacer',
        '40_OCRotator',
    ]
    for n in top:
        if n not in bpy.data.collections:
            scene.collection.children.link(bpy.data.collections.new(n))

    bare = bpy.data.collections['10_OCFlyer-Lite-Bare']
    subs = [
        '11_Fuselage_Pod',
        '12_Boom_Frame',
        '13_Motor_Pods',
        '14_Wings_Front',
        '15_Wings_Rear',
        '16_Pilot_Cage',
        '17_Canopy',
        '18_Pivot_Bearing',
    ]
    for n in subs:
        if n not in bpy.data.collections:
            bare.children.link(bpy.data.collections.new(n))

    _activate_collection('00_Reference')
    bpy.ops.mesh.primitive_cylinder_add(radius=0.20, depth=1.75, location=(0, 0, 0.875))
    proxy = bpy.context.view_layer.objects.active
    proxy.name = 'Reference_Pilot_80kg'
    proxy['bf_material'] = 'EPS_foam'
    proxy['bf_mass_override_kg'] = 80.0

    bpy.ops.wm.save_as_mainfile(filepath=save_path)

    return {
        'backup_path': backup_path,
        'save_path': save_path,
        'top_collections': len(top),
        'sub_collections': len(subs),
        'pilot_reference': proxy.name,
    }


# ---------------------------------------------------------------------------
# Task 9: Chunk 1 - Fuselage pod (FULL STRUCTURAL: lofted skin + bulkheads + longerons + foam)
# ---------------------------------------------------------------------------

def build_chunk1_fuselage(structural=True):
    """Build the fuselage pod: 2.5m x 0.7m x 0.9m sit-supine canoe form.

    If structural=True (default): full structural treatment - 7 lofted cross-section
    skin + 7 bulkheads + 4 longerons + smaller foam core (only seat/feet area).
    If structural=False: OMA Pass-1 fallback (uv_sphere shell + foam).
    """
    _activate_collection('11_Fuselage_Pod')

    if structural:
        from . import aerospace
        tool = aerospace.AerospaceFuselageLofted()
        # Cross-sections matching OCFlyer-Lite spec: 2.5m x 0.7m x 0.9m sit-supine canoe
        # Nose-to-tail along +X. Sit-supine means the pilot is reclined nose-up;
        # widest point is around the shoulders (x~0), narrowing toward feet (x>0)
        # and head (x<0). Heights are taller in the cockpit region (canopy).
        result = tool.execute({
            'cross_sections': [
                [-1.25, 0.05, 0.10],  # nose (pointed)
                [-0.90, 0.20, 0.30],  # pilot head area
                [-0.50, 0.30, 0.40],  # shoulders
                [ 0.00, 0.35, 0.45],  # widest (chest/cockpit)
                [ 0.50, 0.30, 0.40],  # hips
                [ 0.90, 0.20, 0.30],  # knees/feet
                [ 1.25, 0.05, 0.10],  # tail (pointed)
            ],
            'n_circumference': 16,
            'material': 'CF_composite_cured',
            'shell_thickness_mm': 2.0,  # 2mm CF (racing-ultralight typical)
            'with_bulkheads': True,
            'with_longerons': True,
            'longeron_od_mm': 25.0,
            'longeron_wall_mm': 1.5,
            'location': [0.0, 0.0, 0.45],  # raised 0.45m so floor sits ~0
            'name': 'Fuselage',
        })

        # Smaller foam core: only filling the seat-back/floor area
        # (not the canopy region - that's open for the pilot)
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, 0, 0.30))
        foam = bpy.context.view_layer.objects.active
        foam.name = 'Fuselage_Foam_Seat'
        foam.scale = (0.80, 0.25, 0.15)  # 1.6m x 0.5m x 0.3m seat base foam
        bpy.ops.object.transform_apply(scale=True)
        foam['bf_material'] = 'EPS_foam'

        _safe_save()
        return {
            'mode': 'structural',
            'fuselage_result': result.message,
            'foam_seat': foam.name,
        }
    else:
        # OMA fallback (Pass-1 behavior)
        bpy.ops.mesh.primitive_uv_sphere_add(radius=1.0, location=(0, 0, 0.45))
        hull = bpy.context.view_layer.objects.active
        hull.name = 'Fuselage_Hull_Outer'
        hull.scale = (1.25, 0.35, 0.45)
        bpy.ops.object.transform_apply(scale=True)
        hull['bf_material'] = 'CF_composite_cured'
        hull['bf_sheet_thickness_m'] = 0.003

        bpy.ops.mesh.primitive_uv_sphere_add(radius=1.0, location=(0, 0, 0.45))
        foam = bpy.context.view_layer.objects.active
        foam.name = 'Fuselage_Foam_Core'
        foam.scale = (1.20, 0.30, 0.40)
        bpy.ops.object.transform_apply(scale=True)
        foam['bf_material'] = 'EPS_foam'

        _safe_save()
        return {'mode': 'oma', 'hull': hull.name, 'foam': foam.name}


# ---------------------------------------------------------------------------
# Task 10: Chunk 2 - Boom frame + 8 motor pods (4 CW + 4 CCW)
# ---------------------------------------------------------------------------

def build_chunk2_boom_motors():
    """Build 2.4m x 3.6m boom frame + 8 motor pods (T-Motor U13II + 22 inch props)."""
    _activate_collection('12_Boom_Frame')
    tube = aerospace.AerospaceTubeFrame()
    boom_result = tube.execute({
        'nodes': [
            [ 1.80,  1.20, 0.50],
            [ 1.80, -1.20, 0.50],
            [-1.80, -1.20, 0.50],
            [-1.80,  1.20, 0.50],
        ],
        'edges': [
            [0, 1, 50, 2],
            [1, 2, 50, 2],
            [2, 3, 50, 2],
            [3, 0, 50, 2],
        ],
        'joint_style': 'welded',
        'material': '6061_T6_Al',
        'name': 'BoomFrame',
    })

    _activate_collection('13_Motor_Pods')
    motor = aerospace.AerospaceMotorPod()
    positions = [
        (  1.20,  1.20, 0.55, 'CW'),
        ( -1.20,  1.20, 0.55, 'CCW'),
        (  1.20, -1.20, 0.55, 'CCW'),
        ( -1.20, -1.20, 0.55, 'CW'),
        (  1.80,  0.40, 0.55, 'CCW'),
        (  1.80, -0.40, 0.55, 'CW'),
        ( -1.80,  0.40, 0.55, 'CW'),
        ( -1.80, -0.40, 0.55, 'CCW'),
    ]
    motor_results = []
    for x, y, z, rot in positions:
        r = motor.execute({
            'motor_model': 'U13II_Pro',
            'prop_diameter_in': 22,
            'prop_rotation': rot,
            'location': [x, y, z],
            'name': 'MotorPod',
        })
        motor_results.append(r.success)

    cw = sum(1 for o in bpy.data.objects
             if o.name.startswith('MotorPod_') and '_Prop' in o.name
             and o.get('bf_rotation') == 'CW')
    ccw = sum(1 for o in bpy.data.objects
              if o.name.startswith('MotorPod_') and '_Prop' in o.name
              and o.get('bf_rotation') == 'CCW')

    _safe_save()

    return {
        'boom_result': boom_result.message,
        'motor_pods_placed': sum(motor_results),
        'cw_props': cw,
        'ccw_props': ccw,
        'balanced': cw == ccw == 4,
    }


# ---------------------------------------------------------------------------
# Task 11: Chunk 3 - Tandem wings (FULL STRUCTURAL: 3D ribs + tube spar + LE/TE + skin)
# ---------------------------------------------------------------------------

def build_chunk3_wings(structural=True):
    """Build front + rear tandem wings with 2 deg decalage (front pitched up 2 deg).

    structural=True (default): uses aerospace_wing_structural (3D ribs + tube spar + LE/TE).
    structural=False: legacy aerospace_wing_rib_stack (flat ribs, 1D spar).
    """
    _activate_collection('00_Reference')
    airfoil = aerospace.AerospaceAirfoilNaca()
    a_result = airfoil.execute({
        'naca_code': '2412',
        'chord_m': 1.5,
        'resolution': 96,
        'name': 'Airfoil_NACA_2412',
    })

    wing_tool = aerospace.AerospaceWingStructural() if structural else aerospace.AerospaceWingRibStack()
    common_args = {
        'airfoil_object': 'Airfoil_NACA_2412',
        'span_m': 4.1,
        'rib_count': 9,
        'dihedral_deg': 3.0,
        'taper_ratio': 1.0,
        'skin_thickness_mm': 0.3,
    }
    if structural:
        common_args.update({
            'rib_thickness_mm': 3.0,
            'spar_od_mm': 40.0,
            'spar_wall_mm': 2.0,
            'le_od_mm': 20.0,
            'le_wall_mm': 1.0,
            'te_od_mm': 15.0,
            'te_wall_mm': 1.0,
        })

    _activate_collection('14_Wings_Front')
    front_args = dict(common_args, incidence_deg=2.0, name='WingFront', location=[1.50, 0.0, 1.20])
    front = wing_tool.execute(front_args)

    _activate_collection('15_Wings_Rear')
    rear_args = dict(common_args, incidence_deg=0.0, name='WingRear', location=[-1.50, 0.0, 1.20])
    rear = wing_tool.execute(rear_args)

    _safe_save()

    return {
        'mode': 'structural' if structural else 'oma',
        'airfoil': a_result.message,
        'front_wing': front.message,
        'rear_wing': rear.message,
        'decalage_deg': 2.0,
    }


# ---------------------------------------------------------------------------
# Task 12: Chunk 4 - Pilot cage (4130 steel) + canopy (CF shell)
# ---------------------------------------------------------------------------

def build_chunk4_cage_canopy():
    """Build 6-node 4130 steel pilot cage + half-ellipsoid CF canopy shell."""
    _activate_collection('16_Pilot_Cage')
    tube = aerospace.AerospaceTubeFrame()
    cage = tube.execute({
        'nodes': [
            [ 0.50,  0.30, 0.10],
            [ 0.50, -0.30, 0.10],
            [-0.50, -0.30, 0.10],
            [-0.50,  0.30, 0.10],
            [-0.50,  0.30, 1.10],
            [-0.50, -0.30, 1.10],
        ],
        'edges': [
            [0, 1, 30, 1.5],
            [1, 2, 30, 1.5],
            [2, 3, 30, 1.5],
            [3, 0, 30, 1.5],
            [3, 4, 30, 1.5],
            [2, 5, 30, 1.5],
            [4, 5, 30, 1.5],
        ],
        'joint_style': 'welded',
        'material': '4130_steel',
        'name': 'PilotCage',
    })

    _activate_collection('17_Canopy')
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1.0, location=(0, 0, 0.80))
    canopy = bpy.context.view_layer.objects.active
    canopy.name = 'Canopy_Shell'
    canopy.scale = (0.60, 0.35, 0.50)
    bpy.ops.object.transform_apply(scale=True)
    canopy['bf_material'] = 'CF_composite_cured'
    canopy['bf_sheet_thickness_m'] = 0.002

    _safe_save()

    return {
        'cage': cage.message,
        'canopy_name': canopy.name,
        'canopy_dimensions_m': [round(canopy.dimensions.x, 3),
                                 round(canopy.dimensions.y, 3),
                                 round(canopy.dimensions.z, 3)],
    }


# ---------------------------------------------------------------------------
# Task 13: Chunk 5 - Pivot bearing (Architecture beta wing-pivot)
# ---------------------------------------------------------------------------

def build_chunk5_pivot_bearing():
    """Build SKF 7210 BECBP angular contact bearing housing + axle."""
    _activate_collection('18_Pivot_Bearing')

    bpy.ops.mesh.primitive_cylinder_add(radius=0.050, depth=0.025, location=(0, 0, 0.90))
    housing = bpy.context.view_layer.objects.active
    housing.name = 'PivotBearing_Housing'
    housing['bf_material'] = '6061_T6_Al'

    bpy.ops.mesh.primitive_cylinder_add(radius=0.025, depth=0.050, location=(0, 0, 0.90))
    axle = bpy.context.view_layer.objects.active
    axle.name = 'PivotBearing_Axle'
    axle['bf_material'] = '4130_steel'

    _safe_save()

    return {
        'housing': housing.name,
        'axle': axle.name,
    }


# ---------------------------------------------------------------------------
# Phase 1 acceptance gate
# ---------------------------------------------------------------------------

def add_proxy_masses():
    """Add 5 placeholder cubes for non-mesh mass (battery + ESCs + FCC + wiring + pilot iface)."""
    _activate_collection('10_OCFlyer-Lite-Bare')
    proxies = [
        ('Battery_Pack_8kWh',    10.0, (0, 0, 0.30)),
        ('ESC_Block',             2.0, (0, 0, 0.50)),
        ('FCC_PX4_Block',         1.5, (0, 0, 0.55)),
        ('Wiring_Harness',        1.5, (0, 0, 0.50)),
        ('Pilot_Interface_Block', 3.0, (0, 0, 0.70)),
    ]
    results = []
    for name, mass_kg, loc in proxies:
        if name in bpy.data.objects:
            results.append({'name': name, 'mass_kg': mass_kg, 'status': 'already_exists'})
            continue
        bpy.ops.mesh.primitive_cube_add(size=0.10, location=loc)
        obj = bpy.context.view_layer.objects.active
        obj.name = name
        obj['bf_material'] = 'petg_3d_print'
        obj['bf_mass_override_kg'] = mass_kg
        results.append({'name': name, 'mass_kg': mass_kg, 'status': 'placed'})
    _safe_save()
    return results


def reset_collection(collection_name):
    """Delete all mesh objects in the given collection (recursive into sub-collections)."""
    col = bpy.data.collections.get(collection_name)
    if col is None:
        return {'deleted': 0, 'error': "Collection '" + collection_name + "' not found"}

    to_remove = []
    for o in col.all_objects:
        to_remove.append(o.name)
    for name in to_remove:
        if name in bpy.data.objects:
            bpy.data.objects.remove(bpy.data.objects[name], do_unlink=True)
    _safe_save()
    return {'deleted': len(to_remove), 'objects': to_remove[:20]}


def build_lite_full_structural():
    """One-shot rebuild of OCFlyer-Lite-Bare with full structural treatment.

    Resets 10_OCFlyer-Lite-Bare, then chunks 1-5 in sequence with structural=True
    and add_proxy_masses, ending with acceptance_gate.
    """
    reset_collection('10_OCFlyer-Lite-Bare')
    out = {}
    out['chunk1'] = build_chunk1_fuselage(structural=True)
    out['chunk2'] = build_chunk2_boom_motors()
    out['chunk3'] = build_chunk3_wings(structural=True)
    out['chunk4'] = build_chunk4_cage_canopy()
    out['chunk5'] = build_chunk5_pivot_bearing()
    out['proxies'] = add_proxy_masses()
    out['acceptance'] = acceptance_gate(80)
    return out


# ---------------------------------------------------------------------------
# Phase 1.5: OCFlyer-Lite STANDARD - adds 8 DEPOD wing fans + free-floating gimbals
# ---------------------------------------------------------------------------

def build_lite_standard_overlay():
    """Build Standard variant on top of Bare: 8 DEPOD wing fans at quarter chord.

    Creates objects in 20_OCFlyer-Lite-Standard collection. DEPOD fans use the
    MN705S motor model (5 kW peak) with smaller 9-inch props mounted in
    free-floating gimbal rings at the quarter-chord of each wing.

    Per OCFlyer-Lite.md section 2.5: '8 DEPOD wing fans @ T-Motor MN705S, 5 kW each,
    free-floating gimbals at quarter-chord' added to Bare's 8 main motors.
    """
    _activate_collection('20_OCFlyer-Lite-Standard')
    from . import aerospace
    motor = aerospace.AerospaceMotorPod()

    # 4 fans per wing (front + rear), distributed across the span
    # Front wing center: x=1.50; rear: x=-1.50; both at z~1.20
    # Span 4.1m, so quarter-chord positions at y = +/-1.5, +/-0.5 (4 positions per wing)
    fan_positions = []
    for wing_x in (1.50, -1.50):
        for y in (-1.5, -0.5, 0.5, 1.5):
            # CW/CCW alternating for torque balance
            rot = 'CW' if (wing_x > 0) == (y > 0) else 'CCW'
            fan_positions.append((wing_x, y, 1.20, rot))

    results = []
    for x, y, z, rot in fan_positions:
        r = motor.execute({
            'motor_model': 'MN705S',
            'prop_diameter_in': 9,
            'prop_rotation': rot,
            'location': [x, y, z],
            'name': 'DEPOD_Fan',
        })
        results.append(r.success)

    # Mass readout for this Standard overlay
    tool = aerospace.AerospaceMassReadout()
    mr = tool.execute({'selection': '20_OCFlyer-Lite-Standard', 'regulation_target': 'Part_103_strict'})

    _safe_save()
    return {
        'fans_placed': sum(results),
        'overlay_mass_kg': mr.data.get('total_mass_kg') if mr.success else None,
        'message': mr.message if mr.success else None,
    }


# ---------------------------------------------------------------------------
# Phase 2: OCRacer - pure multirotor, no wings, 3 tiers (Hobby / Prosumer / Mod)
# ---------------------------------------------------------------------------

def _racer_motor_config(tier):
    """Per OCRacer.md section 2.5: tier-specific motor configurations."""
    return {
        'Hobby': {
            'count': 8,
            'model': 'MN705S',
            'prop_diameter_in': 18,
            'arm_radius_m': 1.10,  # ~30 ft x 15 ft footprint -> arm out ~1.1m
        },
        'Prosumer': {
            'count': 12,
            'model': 'U13II_Pro',
            'prop_diameter_in': 22,
            'arm_radius_m': 1.40,
        },
        'Mod': {
            'count': 16,
            'model': 'MAD_M50_X12',
            'prop_diameter_in': 26,
            'arm_radius_m': 1.60,
        },
    }[tier]


def build_ocracer_tier(tier='Hobby'):
    """Build an OCRacer tier (Hobby / Prosumer / Mod) in 30_OCRacer collection.

    Uses the shared cockpit pod design (linked to OCFlyer-Lite fuselage). Builds
    a tier-specific boom-arm topology with N motors evenly distributed around
    a horizontal circle at z=0.50.
    """
    cfg = _racer_motor_config(tier)
    n = cfg['count']
    r = cfg['arm_radius_m']

    # Create a sub-collection for this tier
    parent_col = bpy.data.collections.get('30_OCRacer')
    if parent_col is None:
        return {'error': '30_OCRacer collection not found'}

    sub_name = '3' + str(['Hobby', 'Prosumer', 'Mod'].index(tier) + 1) + '_' + tier + '_Tier'
    if sub_name not in bpy.data.collections:
        sub = bpy.data.collections.new(sub_name)
        parent_col.children.link(sub)
    _activate_collection(sub_name)

    # Linked-copy the Lite fuselage parts (share the cockpit pod design)
    fuselage_objs = []
    for name in ['Fuselage_Skin', 'Fuselage_Foam_Seat'] + ['Fuselage_Bulkhead_' + str(i) for i in range(7)] + ['Fuselage_Longeron_Top', 'Fuselage_Longeron_Right', 'Fuselage_Longeron_Bottom', 'Fuselage_Longeron_Left']:
        src = bpy.data.objects.get(name)
        if src is not None:
            new_obj = src.copy()  # linked-data copy (shares mesh, separate object)
            new_obj.name = tier + '_' + src.name
            bpy.context.collection.objects.link(new_obj)
            fuselage_objs.append(new_obj.name)

    # Build the boom-arm tube frame: N spokes radiating from center
    from . import aerospace
    tube = aerospace.AerospaceTubeFrame()
    nodes = [[0, 0, 0.50]]  # center hub
    for i in range(n):
        theta = 2 * math.pi * i / n
        nodes.append([r * math.cos(theta), r * math.sin(theta), 0.50])
    edges = [[0, i + 1, 50, 2] for i in range(n)]
    boom_result = tube.execute({
        'nodes': nodes,
        'edges': edges,
        'joint_style': '3d_printed',  # central hub bracket
        'material': '6061_T6_Al',
        'name': tier + '_BoomArms',
    })

    # Place N motors at the boom tips
    motor = aerospace.AerospaceMotorPod()
    motor_results = []
    for i in range(n):
        theta = 2 * math.pi * i / n
        x = r * math.cos(theta)
        y = r * math.sin(theta)
        rot = 'CW' if i % 2 == 0 else 'CCW'
        mr = motor.execute({
            'motor_model': cfg['model'],
            'prop_diameter_in': cfg['prop_diameter_in'],
            'prop_rotation': rot,
            'location': [x, y, 0.55],
            'name': tier + '_MotorPod',
        })
        motor_results.append(mr.success)

    # Final mass readout
    readout_tool = aerospace.AerospaceMassReadout()
    mr_result = readout_tool.execute({
        'selection': sub_name,
        'regulation_target': 'Part_103_strict',
        'include_pilot_kg': 80,
    })

    _safe_save()
    return {
        'tier': tier,
        'motor_count': n,
        'boom_result': boom_result.message,
        'motors_placed': sum(motor_results),
        'fuselage_linked_objs': len(fuselage_objs),
        'mass_kg': mr_result.data.get('total_mass_kg') if mr_result.success else None,
        'mtow_kg': mr_result.data.get('mtow_kg') if mr_result.success else None,
        'part103_pass': mr_result.data['regulation_check']['pass'] if mr_result.success else None,
        'message': mr_result.message,
    }


def build_ocracer_all_tiers():
    """Build all 3 OCRacer tiers (Hobby, Prosumer, Mod) in 30_OCRacer."""
    return {
        'hobby': build_ocracer_tier('Hobby'),
        'prosumer': build_ocracer_tier('Prosumer'),
        'mod': build_ocracer_tier('Mod'),
    }


# ---------------------------------------------------------------------------
# Phase 3: OCRotator - research/tech demonstrator
# ---------------------------------------------------------------------------

def build_ocrotator():
    """Build OCRotator research variant in 40_OCRotator.

    Per OCRotator.md (research vehicle): tests advanced architectures before
    production. Distinguishing features:
      - Free-floating wing pivots (Architecture C - the *entire* body rotates,
        not just wings; tests passive aerodynamic equilibrium concept)
      - Single wing (canard or tail-aft monoplane, not tandem) for cleaner CFD
      - Same fuselage + pilot cage + 8 motors as Lite
      - Higher service ceiling testing (5000-7000 ft DA target)

    For Phase 1 OMA we model the visible distinguishing geometry:
      - Single high monoplane wing (4.5m span, mid-mounted)
      - 8 motor pods on a single boom-cross (X-pattern, 1.6m arm)
      - Shared fuselage/cage from Lite (linked)
      - Pivot bearing at fuselage-wing interface
    """
    _activate_collection('40_OCRotator')

    # Linked-copy fuselage parts
    fuselage_obj_names = [
        'Fuselage_Skin', 'Fuselage_Foam_Seat',
    ] + ['Fuselage_Bulkhead_' + str(i) for i in range(7)] \
      + ['Fuselage_Longeron_Top', 'Fuselage_Longeron_Right',
         'Fuselage_Longeron_Bottom', 'Fuselage_Longeron_Left']
    linked = []
    for name in fuselage_obj_names:
        src = bpy.data.objects.get(name)
        if src is not None:
            new_obj = src.copy()
            new_obj.name = 'OCRotator_' + src.name
            bpy.context.collection.objects.link(new_obj)
            linked.append(new_obj.name)

    # Single high monoplane wing (NACA 4412 for higher lift testing)
    from . import aerospace
    airfoil = aerospace.AerospaceAirfoilNaca()
    airfoil.execute({
        'naca_code': '4412',
        'chord_m': 1.4,
        'resolution': 96,
        'name': 'OCRotator_Airfoil_4412',
    })
    wing_tool = aerospace.AerospaceWingStructural()
    wing_result = wing_tool.execute({
        'airfoil_object': 'OCRotator_Airfoil_4412',
        'span_m': 4.5,
        'rib_count': 11,
        'rib_thickness_mm': 3.0,
        'dihedral_deg': 4.0,  # slightly more dihedral for research testing
        'incidence_deg': 1.5,
        'taper_ratio': 0.85,  # slight taper for cleaner tip vortex
        'spar_od_mm': 45.0,
        'spar_wall_mm': 2.5,
        'le_od_mm': 22.0,
        'le_wall_mm': 1.0,
        'te_od_mm': 16.0,
        'te_wall_mm': 1.0,
        'skin_thickness_mm': 0.3,
        'name': 'OCRotator_Wing',
        'location': [0.0, 0.0, 1.40],  # mid-mounted high wing
    })

    # 8-motor X-cross at z=0.50 (single cross, not 4 booms)
    r = 1.40
    tube = aerospace.AerospaceTubeFrame()
    boom_result = tube.execute({
        'nodes': [
            [0, 0, 0.50],
            [r, 0, 0.50], [-r, 0, 0.50],
            [0, r, 0.50], [0, -r, 0.50],
            [r * 0.7, r * 0.7, 0.50], [-r * 0.7, r * 0.7, 0.50],
            [r * 0.7, -r * 0.7, 0.50], [-r * 0.7, -r * 0.7, 0.50],
        ],
        'edges': [[0, i, 45, 2] for i in range(1, 9)],
        'joint_style': '3d_printed',
        'material': '6061_T6_Al',
        'name': 'OCRotator_BoomCross',
    })

    motor = aerospace.AerospaceMotorPod()
    motor_results = []
    for i in range(1, 9):
        node = [
            [r, 0, 0.50], [-r, 0, 0.50],
            [0, r, 0.50], [0, -r, 0.50],
            [r * 0.7, r * 0.7, 0.50], [-r * 0.7, r * 0.7, 0.50],
            [r * 0.7, -r * 0.7, 0.50], [-r * 0.7, -r * 0.7, 0.50],
        ][i - 1]
        rot = 'CW' if i % 2 == 0 else 'CCW'
        mr = motor.execute({
            'motor_model': 'U13II_Pro',
            'prop_diameter_in': 22,
            'prop_rotation': rot,
            'location': [node[0], node[1], 0.55],
            'name': 'OCRotator_MotorPod',
        })
        motor_results.append(mr.success)

    # Pivot bearing for Architecture C (full body pivots, not just wings)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.060, depth=0.030, location=(0, 0, 0.90))
    pivot_h = bpy.context.view_layer.objects.active
    pivot_h.name = 'OCRotator_PivotBearing_Housing'
    pivot_h['bf_material'] = '6061_T6_Al'

    bpy.ops.mesh.primitive_cylinder_add(radius=0.030, depth=0.060, location=(0, 0, 0.90))
    pivot_a = bpy.context.view_layer.objects.active
    pivot_a.name = 'OCRotator_PivotBearing_Axle'
    pivot_a['bf_material'] = '4130_steel'

    # Mass readout
    readout_tool = aerospace.AerospaceMassReadout()
    mr_result = readout_tool.execute({
        'selection': '40_OCRotator',
        'regulation_target': 'EAB',  # research variant -> EAB, no Part-103 cap
        'include_pilot_kg': 80,
    })

    _safe_save()
    return {
        'fuselage_linked_objs': len(linked),
        'wing_result': wing_result.message,
        'boom_result': boom_result.message,
        'motors_placed': sum(motor_results),
        'pivot_bearing': [pivot_h.name, pivot_a.name],
        'mass_kg': mr_result.data.get('total_mass_kg') if mr_result.success else None,
        'mtow_kg': mr_result.data.get('mtow_kg') if mr_result.success else None,
        'message': mr_result.message,
    }


# ---------------------------------------------------------------------------
# Phase 1 acceptance gate
# ---------------------------------------------------------------------------

def acceptance_gate(pilot_kg=80.0):
    """Run mass_readout against Part-103 strict on the entire OCFlyer-Lite-Bare collection."""
    tool = aerospace.AerospaceMassReadout()
    result = tool.execute({
        'selection': '10_OCFlyer-Lite-Bare',
        'regulation_target': 'Part_103_strict',
        'include_pilot_kg': pilot_kg,
    })
    if not result.success:
        return {'pass': False, 'error': result.message}

    bd_sorted = sorted(result.data['per_component_breakdown'],
                        key=lambda x: -x['mass_kg'])
    return {
        'pass': result.data['regulation_check']['pass'],
        'message': result.message,
        'total_mass_kg': result.data['total_mass_kg'],
        'mtow_kg': result.data['mtow_kg'],
        'cg_xyz_m': result.data['cg_xyz_m'],
        'cap_kg': result.data['regulation_check']['cap_kg'],
        'margin_kg': result.data['regulation_check']['margin_kg'],
        'top_5_components': bd_sorted[:5],
        'object_count': len(bd_sorted),
    }
