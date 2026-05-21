# Aerospace Tools — BlenderForge Extension

5-tool aerospace extension for the [BlenderForge](https://github.com/OpenCircuitDev/BlenderForge) Blender plugin, plus an OCFlyer-Lite modeling pipeline that uses those tools to build the family in `../models/OCFlyer-Family.blend`.

## Files

| File | Purpose |
|---|---|
| `aerospace.py` | 5 BlenderForge tool classes + NACA 4-digit airfoil helper + 3 LUTs (material density, motor mass, regulation cap). |
| `aerospace_smoke.py` | Level-2 execution-tests harness (`run_all()`). Manual-invoke only — does NOT auto-run via `discover_tools` because it creates geometry. |
| `ocflyer_modeling.py` | OCFlyer-Lite Bare modeling pipeline (init_scene + 5 chunks + acceptance gate). |

## The 5 tools

| Tool | Purpose | Annotation |
|---|---|---|
| `aerospace_motor_pod` | Generate motor + prop + mount-plate cluster | modifying |
| `aerospace_airfoil_naca` | NACA 4-digit airfoil profile as 2D mesh | modifying |
| `aerospace_wing_rib_stack` | Sweep airfoil along span → rib array + skin | modifying |
| `aerospace_tube_frame` | Tube space-frame from node graph + cluster joints | modifying |
| `aerospace_mass_readout` | Sum mass × CG, Part-103 compliance check | reading |

See [`../../docs/specs/blender-design.md`](../../docs/specs/blender-design.md) §2 for the full parameter contracts.

## Installation

Drop `aerospace.py`, `aerospace_smoke.py`, and `ocflyer_modeling.py` into your BlenderForge plugin's `tools/` directory:

```
<blender-addons>/BlenderForge/tools/aerospace.py
<blender-addons>/BlenderForge/tools/aerospace_smoke.py
<blender-addons>/BlenderForge/tools/ocflyer_modeling.py
```

Then add `"aerospace"` to the `tool_modules` list in `BlenderForge/core/tool_registry.py` so the module is picked up by `discover_tools()`.

Reload the addon:

```powershell
$body = '{"module_pattern":"BlenderForge","addon_name":"BlenderForge","delete_pyc":true,"defer_seconds":0.5}'
Invoke-RestMethod -Uri "http://localhost:8400/bf/tool/addon_force_reload" -Method POST -ContentType "application/json" -Body $body
```

Wait ~3 seconds and verify:

```powershell
(Invoke-RestMethod "http://localhost:8400/bf/status").tools_registered
```

Expect your tool count to increase by 5.

## Running the smoke harness

From any HTTP client (with Blender running):

```powershell
$body = '{"code":"from BlenderForge.tools.aerospace_smoke import run_all; run_all()"}'
Invoke-RestMethod -Uri "http://localhost:8400/bf/tool/code_execute" -Method POST -ContentType "application/json" -Body $body
```

Expected output: `5/5 tests passed.`

Or from Blender's Python console:

```python
from BlenderForge.tools.aerospace_smoke import run_all
run_all()
```

## Modeling the OCFlyer-Lite Bare

`ocflyer_modeling.py` provides `init_scene` plus one function per modeling chunk. Each chunk is independently invocable from the BlenderForge `code_execute` HTTP tool. See [`../../docs/plans/blender-implementation.md`](../../docs/plans/blender-implementation.md) for the full step-by-step.

## Authoring gotchas

Three non-obvious BlenderForge tool-authoring failure modes are documented at [`../../docs/knowledge/blenderforge-authoring-gotchas.md`](../../docs/knowledge/blenderforge-authoring-gotchas.md) — worth re-reading before editing this module.
