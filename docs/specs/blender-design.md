# O.C. Flyer Family — Blender Design Spec

**Date:** 2026-05-20
**Status:** Approved (brainstorm complete; implementation in flight per [`../plans/blender-implementation.md`](../plans/blender-implementation.md))
**Subject:** Parametric Blender model of the O.C. Open Source Family of ultralight eVTOL aircraft, modeled via the BlenderForge plugin with a 5-tool aerospace extension.
**Source authority:** [`OCFlyer-Lite.md`](OCFlyer-Lite.md) + [`OCRacer.md`](OCRacer.md) + [`OCRotator.md`](OCRotator.md) + [`00-INDEX.md`](00-INDEX.md).

## 1. Overview

This spec covers a 3-phase Blender modeling effort for the **OC Family** — three open-source single-occupant ultralight eVTOL aircraft sharing a common cockpit + motor module + 4130 pilot cage. Models are produced through the **BlenderForge** plugin (in-Blender HTTP server on port 8400) extended with a new `aerospace.py` tool module providing 5 parametric aerospace primitives.

**Three-phase family progression:**

| Phase | Vehicle | Architecture | Source spec |
|---|---|---|---|
| **Phase 1** | OCFlyer-Lite **Bare** | Tandem-wing tilt-body, 8 main motors, no DEPOD fans | [`OCFlyer-Lite.md`](OCFlyer-Lite.md) §2 (Bare column) |
| Phase 1.5 (optional) | OCFlyer-Lite **Standard** | Phase 1 + 8 DEPOD wing fans + free-floating gimbals | [`OCFlyer-Lite.md`](OCFlyer-Lite.md) §2 (Standard column) |
| **Phase 2** | OCRacer | Pure VTOL multirotor, no wings, 3 tiers (Hobby/Prosumer/Mod) | [`OCRacer.md`](OCRacer.md) §2 |
| **Phase 3** | OCRotator | Research/tech demonstrator (configuration TBD per source doc) | [`OCRotator.md`](OCRotator.md) |

**Fidelity strategy (hybrid, locked):**

- **Pass 1:** Outer mold line (OMA) for each vehicle. Clean, low-to-medium polycount, real-world dimensioned, suitable for visualization and silhouette review.
- **Pass 2:** Structural drill-down on sub-assemblies (wing box, motor pylons, pilot cage clusters) once Pass 1 is approved.
- **Final goal:** Engineering-grade where it matters — ribs/spars, mass props, CG calculation, Part-103 compliance check. STEP/OBJ export for engineering review when reached.

**Workflow approach (locked):**

- **Approach B (toolkit-first, big-bang):** Build all 5 aerospace tools first, then model. Trade-off accepted: ~4–8h of plugin dev before first vehicle mesh, in exchange for maximum parametric reuse across the family.

## 2. Aerospace Toolkit (BlenderForge extension)

New module: `blender/tools/aerospace.py`. Registered alongside the existing tool modules via the existing `register_tools(registry)` pattern. No infrastructure changes to the BlenderForge plugin core.

All 5 tools subclass `BlenderForgeTool`, implement `get_info()` and `execute(params)`, return `ToolResult.ok(message, data=...)` or `ToolResult.error(message)`. Family/tier metadata: `family="BlenderForge"`, `tier="base"`, `product_code="BLDR"`, `category="Aerospace"`.

### 2.1 `aerospace_motor_pod`

Generate a motor + propeller + mount-plate cluster as a Blender empty (parent) with three child meshes (motor body, propeller, mount plate).

**Parameters:**

| Name | Type | Default | Description |
|---|---|---|---|
| `motor_model` | string | `"U13II_Pro"` | One of: `U13II_Pro`, `MN705S`, `MAD_M50_X12`. Drives body dimensions, mass, and visual proportions. |
| `prop_diameter_in` | number | 22 | Propeller diameter in inches. Standard OC family values: 18 / 22 / 26. |
| `prop_rotation` | string | `"CW"` | `CW` or `CCW`. Drives blade pitch direction and a visual marker (text "CW"/"CCW" on the mount plate). |
| `mount_axis` | string | `"Z+"` | Thrust axis. `Z+` for upward thrust. Future: `Y+` for tractor, `X+` etc. |
| `location` | array | `[0,0,0]` | World location of mount-plate center. |
| `name` | string | `"MotorPod"` | Object name prefix. |

**Output:** empty parent `<name>_<index>` with children `<name>_<index>_Motor`, `<name>_<index>_Prop`, `<name>_<index>_MountPlate`. Mass-property userdata attached to each child for tool #5.

**Reuse:** Lite 8×, Racer Hobby 8×, Racer Prosumer 12×, Racer Mod 16×, Rotator 8+×.

### 2.2 `aerospace_airfoil_naca`

Generate a NACA 4-digit airfoil profile as a 2D mesh in the XY plane (chord along +X, thickness in ±Y).

**Parameters:**

| Name | Type | Default | Description |
|---|---|---|---|
| `naca_code` | string | `"2412"` | 4-digit NACA code. First digit: max camber as % of chord. Second: position of max camber in tenths of chord. Last two: max thickness as % of chord. |
| `chord_m` | number | 1.5 | Chord length in meters. OCFlyer-Lite default: 1.5 m. |
| `resolution` | number | 64 | Number of points along chord (upper + lower surfaces, total = 2 × resolution − 1). |
| `name` | string | `"Airfoil"` | Object name. |

**Output:** flat 2D mesh object. Origin at leading edge. Returns `ToolResult.ok` with mesh handle for downstream chaining into tool #3.

**Reuse:** input to `aerospace_wing_rib_stack`. NACA 2412 is the OCFlyer-Lite baseline (configurable per wing).

### 2.3 `aerospace_wing_rib_stack`

Sweep an airfoil profile along a spar axis to produce a rib array + outer skin shell.

**Parameters:**

| Name | Type | Default | Description |
|---|---|---|---|
| `airfoil_object` | string | (required) | Name of an existing airfoil mesh (typically from tool #2). |
| `span_m` | number | 4.1 | Wing span in meters (root-to-tip × 2, full wing). |
| `rib_count` | number | 9 | Number of ribs across full span (odd → symmetric about centerline). |
| `dihedral_deg` | number | 3 | Dihedral angle in degrees. OCFlyer-Lite: 3°. |
| `incidence_deg` | number | 0 | Angle-of-incidence at root in degrees. Front wing = 2°; rear wing = 0° (gives 2° decalage). |
| `taper_ratio` | number | 1.0 | Tip chord / root chord. 1.0 = rectangular planform (OCFlyer-Lite default). |
| `skin_thickness_mm` | number | 0.3 | Polyfiber Dacron skin shell thickness. |
| `name` | string | `"Wing"` | Object name prefix. |

**Output:** parent empty `<name>` with children `<name>_Rib_<n>`, `<name>_Spar`, `<name>_Skin`. Material assignments: ribs → 6061-T6 Al, spar → 6061-T6 Al, skin → Polyfiber Dacron.

**Reuse:** OCFlyer-Lite front wing, OCFlyer-Lite rear wing, Rotator experimental wing configs.

### 2.4 `aerospace_tube_frame`

Build an aluminum tube space-frame from a node graph (points + connectivity). Cluster joints at N≥3-tube intersections are generated as either welded fillets (TIG style) or 3D-printed bracket geometry.

**Parameters:**

| Name | Type | Default | Description |
|---|---|---|---|
| `nodes` | array | (required) | Array of `[x, y, z]` triples in meters. Each entry defines a tube intersection point. |
| `edges` | array | (required) | Array of `[a_index, b_index, OD_mm, wall_mm]`. `a_index`/`b_index` reference `nodes`. |
| `joint_style` | string | `"welded"` | `"welded"` (smooth fillet, TIG style) or `"3d_printed"` (printable bracket with bolt holes). |
| `material` | string | `"6061_T6_Al"` | `"6061_T6_Al"` (booms, fuselage frame) or `"4130_steel"` (pilot cage). Drives density in tool #5. |
| `name` | string | `"Frame"` | Object name prefix. |

**Output:** parent empty `<name>` with children `<name>_Tube_<n>` (one per edge) and `<name>_Joint_<n>` (one per node). Each tube child carries length × cross-section × density userdata for tool #5.

**Reuse:** all 3 vehicles. OCFlyer-Lite Bare uses 2 instances (boom frame 2.4m × 3.6m, pilot cage). OCRacer uses 2–3 instances (aluminum extrusion frame, pilot cage, CF boom array). OCRotator: TBD per research config.

### 2.5 `aerospace_mass_readout`

Sum mass × center-of-gravity for selected objects using a material-density LUT. Report MTOW, CG location, and headroom against the selected regulatory cap.

**Parameters:**

| Name | Type | Default | Description |
|---|---|---|---|
| `selection` | string | `"active_collection"` | One of: `"active_collection"`, `"selected_objects"`, or a specific collection name. |
| `material_overrides` | object | `{}` | Map of `{object_name: material_key}` for per-object overrides (e.g., motor part with manufacturer mass). |
| `regulation_target` | string | `"Part_103_strict"` | `"Part_103_strict"` (115 kg cap), `"Part_103_safety_exclusion"` (115 kg + BRS/flotation), or `"EAB"` (no cap). |
| `include_pilot_kg` | number | 80 | Pilot mass to add for MTOW calculation. |

**Output:** `ToolResult.ok` with `data` containing:
- `total_mass_kg`
- `cg_xyz_m` (world coordinates, weighted centroid)
- `per_component_breakdown` (list of `{name, mass_kg, material, volume_m3}`)
- `regulation_check` (`{cap_kg, current_kg, margin_kg, pass}`)
- `mtow_kg` (current + pilot)

**Material density LUT (embedded in tool):**

| Material key | Density | Use case |
|---|---|---|
| `6061_T6_Al` | 2700 kg/m³ | Frame tubes, wing spars, motor mount plates |
| `4130_steel` | 7850 kg/m³ | Pilot cage cluster tubes |
| `CF_composite_cured` | 1600 kg/m³ | Cockpit pod hull, canopy structure |
| `EPS_foam` | 32 kg/m³ | Flotation, hull core |
| `polyfiber_dacron_covered` | 0.18 kg/m² (sheet) | Wing skin, body fairings — treated as surface mass not volumetric |
| `petg_3d_print` | 1270 kg/m³ | Printed bracket joints |

Motor masses are looked up by `motor_model` (parametric overrides), not derived from density × volume.

**Reuse:** all 3 vehicles. Run at the end of every modeling chunk to verify mass envelope.

### 2.6 Tool authoring + registration plan

Each tool is a class in `blender/tools/aerospace.py`. At module bottom:

```python
def register_tools(registry):
    registry.register(AerospaceMotorPod())
    registry.register(AerospaceAirfoilNaca())
    registry.register(AerospaceWingRibStack())
    registry.register(AerospaceTubeFrame())
    registry.register(AerospaceMassReadout())
```

Plus one line addition to `BlenderForge/core/tool_registry.py` `discover_tools()` to import `aerospace`. Total integration touch: 1 new file + 1 line in registry.

## 3. Phase 1 Modeling Plan — OCFlyer-Lite Bare

Each chunk closes with a one-change-one-verify gate: screenshot + `aerospace_mass_readout` run against the chunk's mass target.

### Chunk 1: Fuselage pod

**Deliverable:** Sit-supine canoe-form cockpit pod, sealed CF + foam-cored composite tub.
**Spec target:** 2.5m length × 0.7m width × 0.9m height. ~14 kg (CF shell + EPS foam core).
**Tools used:** existing Blender primitives (cube, cylinder), boolean, bevel, subsurface; loft from cross-sections via existing BlenderForge `modeling_*` tools. No new aerospace tools required.
**Verify:** screenshot from 4 orthographic + 1 perspective view; mass readout against ~14 kg target.

### Chunk 2: Boom frame + motor pod array

**Deliverable:** 4-boom aluminum tube frame, 2.4m × 3.6m envelope, with 8 motor pods at boom tips (4 CW + 4 CCW).
**Spec target:** OD-50mm × 2mm wall 6061-T6 Al tubes (typical ultralight boom dimensions; final OD to be locked from BoM); 8× T-Motor U13II Pro + 22" CF prop. ~28 kg total (frame + motors + props).
**Tools used:** `aerospace_tube_frame` (1 call defining boom node graph) + `aerospace_motor_pod` ×8.
**Verify:** screenshot showing 4 CW + 4 CCW marker visibility; mass readout against ~28 kg target.

### Chunk 3: Tandem wings

**Deliverable:** Front and rear wings, NACA 2412 airfoil, 4.1m span × 1.5m chord, 3° dihedral, 2° decalage (front wing +2° incidence, rear wing 0°).
**Spec target:** 6 m² total wing area (Bare config). Al spar + 9 ribs per wing + Dacron skin. ~12 kg total (both wings).
**Tools used:** `aerospace_airfoil_naca` (1 call producing reusable airfoil profile) + `aerospace_wing_rib_stack` ×2 (front + rear, with different `incidence_deg`).
**Verify:** screenshot showing dihedral and decalage clearly; mass readout against ~12 kg target.

### Chunk 4: Pilot cage + canopy

**Deliverable:** 4130 steel tube cluster pilot cage integrated to fuselage pod attach points; CF canopy shell.
**Spec target:** ~12 kg cage + ~3 kg canopy.
**Tools used:** `aerospace_tube_frame` (1 call with `material="4130_steel"` and node graph for cage) + existing tools for canopy shell.
**Verify:** screenshot showing pilot envelope clearance; mass readout against ~15 kg target.

### Chunk 5: Pivot bearing housing + integration

**Deliverable:** Architecture β wing-pivot attach point — housing for SKF 7210 BECBP angular contact bearing connecting the wing sub-frame to the fuselage.
**Spec target:** Bearing envelope ~80mm OD × ~50mm ID per SKF spec. Housing + retainer ~2 kg.
**Tools used:** existing primitives + boolean.
**Verify:** screenshot of pivot assembly; final mass readout for the full Bare airframe.

### Phase 1 acceptance criteria

- All 8 motors counter-rotation-marked.
- Wings present 3° dihedral + 2° decalage visibly.
- Architecture β pivot point identified.
- `aerospace_mass_readout` on the `10_OCFlyer-Lite-Bare` collection reports `pass: true` against `Part_103_strict` cap (115 kg cap, ~26 kg margin per [`OCFlyer-Lite.md`](OCFlyer-Lite.md) §2.2 Bare column).
- Final empty-weight target = 89 kg ± 5 kg (per Bare column). Chunks 1–5 produce ~71 kg of *structural + motor mass*; the remaining ~18 kg is non-mesh: battery pack (~10 kg for 8 kWh at 14s4p Molicel P50B), ESCs (~2 kg), FCC + wiring harness (~3 kg), pilot interface (stick/collective/pedals/display, ~3 kg). These are added to the readout as **proxy mass overrides** via tool #5 `material_overrides` (no mesh geometry in Pass 1).

## 4. Blender Scene + Collection Layout

Single `.blend` file: [`../../blender/models/OCFlyer-Family.blend`](../../blender/models/OCFlyer-Family.blend).

```
OCFlyer-Family.blend
├── 00_Reference                              # blueprint planes, dimension callouts, scale rigs
│   ├── Reference_Pilot_80kg                  # placeholder 1.75m tall human for scale
│   ├── Reference_Dimensions_Top
│   ├── Reference_Dimensions_Side
│   └── Reference_Dimensions_Front
├── 10_OCFlyer-Lite-Bare                      # Phase 1 deliverable
│   ├── 11_Fuselage_Pod                       # Chunk 1
│   ├── 12_Boom_Frame                         # Chunk 2 (tube_frame instance)
│   ├── 13_Motor_Pods                         # Chunk 2 (motor_pod × 8 instances)
│   ├── 14_Wings_Front                        # Chunk 3 (wing_rib_stack instance, incidence=2°)
│   ├── 15_Wings_Rear                         # Chunk 3 (wing_rib_stack instance, incidence=0°)
│   ├── 16_Pilot_Cage                         # Chunk 4 (tube_frame instance, 4130 steel)
│   ├── 17_Canopy                             # Chunk 4
│   └── 18_Pivot_Bearing                      # Chunk 5
├── 20_OCFlyer-Lite-Standard                  # Phase 1.5: linked-copy of Bare + adds:
│   └── 21_DEPOD_Wing_Fans                    # 8 × T-Motor MN705S in free-floating gimbals
├── 30_OCRacer                                # Phase 2: removes wings, reshapes boom
│   ├── 31_Hobby_Tier                         # 8× MN705S, octocopter X
│   ├── 32_Prosumer_Tier                      # 12× U13II Pro, dodecacopter
│   └── 33_Mod_Tier                           # 16× MAD M50, hexadecacopter
└── 40_OCRotator                              # Phase 3: research variant
    └── (configuration TBD per OCRotator.md spec)
```

**Cross-vehicle reuse via Blender linked data:**

The motor pod template, pilot cage tube frame, and fuselage pod are stored as primary mesh-data blocks in the OCFlyer-Lite-Bare collection. Other vehicles (Standard, Racer, Rotator) reference these as **linked duplicates** (`Alt+D` in Blender, or `bpy.ops.object.duplicate_linked` programmatically). One edit to the source mesh propagates to all instances.

**Rationale for single .blend file:** the OC Family is genuinely a parametric family — same cockpit, same motor module, same pilot cage. Single file with linked-data instancing makes this concrete. If the family were truly separate aircraft we'd split files; here, the shared infrastructure is the point.

## 5. Material Density LUT (mirror of tool #5)

See §2.5 for the embedded LUT. Authoritative source = the tool implementation. This section exists so reviewers can see the assumptions without reading code.

Motor mass overrides (parametric per `motor_model` in tool #1):

| Motor model | Mass (kg, motor only) | Use |
|---|---|---|
| T-Motor U13II Pro KV80 | 1.5 | OCFlyer-Lite Bare/Standard main motors; OCRacer Prosumer |
| T-Motor MN705S | 0.85 | DEPOD wing fans (Standard); OCRacer Hobby |
| MAD M50 X12 | 1.8 | OCRacer Mod |

Battery, ESC, FCC, and pilot-interface mass values are part-specific and applied via `material_overrides` parameter on tool #5, not via density × volume.

## 6. Family Progression Reuse Map

| Component | Lite Bare | Lite Standard | Racer Hobby | Racer Prosumer | Racer Mod | Rotator |
|---|---|---|---|---|---|---|
| Fuselage pod | ✓ base | linked | linked (sit-inside variant) | linked | linked | linked |
| Pilot cage | ✓ base | linked | linked | linked | linked | linked |
| Motor pod template | ✓ ×8 (U13II) | ×8 + DEPOD ×8 (MN705S) | ×8 (MN705S) | ×12 (U13II) | ×16 (MAD M50) | ×8+ (research) |
| Boom frame | ✓ 2.4×3.6 | linked | reshape: octocopter-X | reshape: dodecacopter | reshape: hexadecacopter | research |
| Tandem wings | ✓ base | linked + gimbals | (none) | (none) | (none) | experimental variants |
| Pivot bearing | ✓ Architecture β | linked | (none) | (none) | (none) | optional |
| Canopy | ✓ base | linked | linked (different shell?) | linked | linked | linked |

Phase 1 (Lite Bare) produces every base component. Phase 1.5 (Lite Standard) adds exactly one new component type (DEPOD fan unit) and 8 instances of it. Phase 2 (OCRacer) reuses fuselage + pilot cage + motor pod template + canopy, reshapes the boom frame, removes wings + pivot bearing. Phase 3 (OCRotator) cherry-picks per the research configuration specified in [`OCRotator.md`](OCRotator.md).

## 7. Out of Scope (this spec)

- **CFD validation.** Aerodynamic correctness of Architecture β, free-floating gimbal flutter, blown-lift CFD — these are noted as open items in [`OCFlyer-Lite.md`](OCFlyer-Lite.md) §9 and remain outside Blender's scope.
- **PX4 / FCC configuration.** Flight controller tuning is not a Blender concern.
- **Build/manufacturing drawings.** STEP export will come, but full machine-shop drawings (welding fixtures, tolerance stack-ups) are explicitly Pass-2 work or beyond.
- **UE5 integration.** When ready, the airframe can be exported via the existing BlenderForge `export_ue5_ready` (FBX) for use in downstream Unreal projects, but that is a Phase 4 concern.
- **Animation.** Wing pivot animation (Architecture β rotation), propeller spin, control-surface deflection — all deferred to a separate animation spec.

## 8. Open Questions / Deferred Decisions

| # | Question | Defer to |
|---|---|---|
| 1 | Specific NACA airfoil code for tandem wings — 2412 is a placeholder, may need 0012 (symmetric) or 4412 (higher lift) | First test mesh + visual review |
| 2 | Exact tube OD/wall for booms — 50mm × 2mm assumed, verify against locked BoM | BoM catalog pull, before Chunk 2 verify |
| 3 | OCRotator configuration — currently TBD | Phase 3 start, requires re-reading [`OCRotator.md`](OCRotator.md) for research-config decisions |
| 4 | Whether to model elevons + rudder as part of Chunk 3 or defer to a separate "control surfaces" chunk | Chunk 3 verify |
| 5 | Motor pod visual fidelity — should the prop have realistic CF blade twist, or a stylized 4-blade representation? | Tool #1 implementation, before first wet-run |

## 9. References

- [`OCFlyer-Lite.md`](OCFlyer-Lite.md) — primary source (Bare specs in §2)
- [`OCRacer.md`](OCRacer.md) — Phase 2 source
- [`OCRotator.md`](OCRotator.md) — Phase 3 source
- [`00-INDEX.md`](00-INDEX.md) — family master index
- [`../plans/blender-implementation.md`](../plans/blender-implementation.md) — step-by-step implementation plan
- [BlenderForge plugin (OpenCircuitDev)](https://github.com/OpenCircuitDev/BlenderForge) — the host plugin this toolkit extends

## 10. Next Steps

See [`../plans/blender-implementation.md`](../plans/blender-implementation.md) for the executable step-by-step plan that builds the 5 tools then drives the Phase 1 (OCFlyer-Lite Bare) modeling chunks.
