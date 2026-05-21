---
title: "BlenderForge Tool-Authoring Gotchas"
type: "Reference"
date: 2026-05-20
tags: [blenderforge, authoring, gotchas, reference]
---

# BlenderForge Tool-Authoring Gotchas

Three non-obvious failure modes that cause silent registration drops or 400 errors when authoring tools for the [BlenderForge](https://github.com/OpenCircuitDev/BlenderForge) Blender plugin. Captured 2026-05-20 during OCFlyer aerospace toolkit development (5 new tools added to BlenderForge 1.0.0 / Blender 5.0.1). All three burned 5-15 minutes each; banking them so they don't again.

## 1. `ToolAnnotations.reading()` is the read-only classmethod — NOT `.read_only()`

`ToolAnnotations.read_only` is a `__slots__` attribute (member descriptor). Calling it as a method (`ToolAnnotations.read_only()`) raises:

```
TypeError: 'member_descriptor' object is not callable
```

The exception fires during `self_test()` at registry-init time, which causes the tool to be silently removed via the `del self._tools[name]` path in BlenderForge's `tool_registry.py`. Symptom: `/bf/status` shows a tool count that's one lower than expected, no exception visible to HTTP callers.

**Correct API:**

| For | Use |
|---|---|
| Read-only tool (no side effects) | `ToolAnnotations.reading()` |
| Modifying tool (default) | `ToolAnnotations.modifying()` |
| Destructive tool (irreversible) | `ToolAnnotations.destructive_op()` |

## 2. `addon_force_reload` is canonical; `bpy.ops.blenderforge.reload_tools()` is not

Two reload paths exist in BlenderForge:

- **`bpy.ops.blenderforge.reload_tools()`** — drops `BlenderForge.tools.*` from `sys.modules`, clears the registry, re-runs `discover_tools()`. Fast (~4s), no HTTP-server bounce.
- **`addon_force_reload` BFTool** — full addon disable+enable via `bpy.app.timers`, ~1s server bounce.

The lighter `reload_tools` op **looks** sufficient, but it has a critical gap: `tools/code_execution.py`'s `_executor` module-level reference is injected at addon-enable time (in `__init__.py`), NOT by `register_tools(registry)`. After `reload_tools`, the new `code_execution` module reloads with `_executor = None`, and every subsequent `code_execute` call returns:

```
{"success": false, "message": "Script executor not initialized"}
```

i.e. **HTTP 400 on every code_execute call** until you do a full `addon_force_reload`. Pragma: **always use `addon_force_reload`** unless you're 100% sure no future call needs `code_execute`.

Reload pattern that works reliably:

```powershell
$body = '{"module_pattern":"BlenderForge","addon_name":"BlenderForge","delete_pyc":true,"defer_seconds":0.5}'
Invoke-RestMethod -Uri "http://localhost:8400/bf/tool/addon_force_reload" -Method POST -ContentType "application/json" -Body $body | Out-Null
Start-Sleep -Seconds 3
```

## 3. PowerShell + ConvertTo-Json mangles multi-line Python with `"`

The `code_execute` BFTool takes a `code` parameter containing arbitrary Python. When that Python contains double-quoted strings like `print("foo")`, PowerShell's `ConvertTo-Json` produces JSON that BFServer's HTTP layer rejects with 400 Bad Request (the response body is empty, so the failure is opaque from the PowerShell side).

The probe `print(1)` works. `print("foo")` does not. Multi-line strings via `@'...'@` and `@"..."@` also fail unpredictably.

**Reliable patterns:**

1. **One-line Python with semicolons** — works as long as no inner `"`:
   ```powershell
   $body = '{"code":"import bpy; print(len(bpy.data.objects))"}'
   ```

2. **`chr()` builds for string literals** — bypasses JSON escaping entirely:
   ```powershell
   # "Smoke" via chr(83)+chr(109)+chr(111)+chr(107)+chr(101)
   $body = '{"code":"prefix = chr(83)+chr(109)+chr(111)+chr(107)+chr(101); print(prefix)"}'
   ```

3. **Write the Python to a `.py` file in `BlenderForge/tools/`, then import + call** — best for any test harness that needs >2 lines:
   ```python
   # file: BlenderForge/tools/aerospace_smoke.py
   def run_all(): ...
   ```
   ```powershell
   $body = '{"code":"from BlenderForge.tools.aerospace_smoke import run_all; run_all()"}'
   ```

The smoke harness pattern (#3) is the canonical move for any multi-step test against BlenderForge.

## Cross-references

- Source files in this repo: [`../../blender/tools/aerospace.py`](../../blender/tools/aerospace.py), [`../../blender/tools/aerospace_smoke.py`](../../blender/tools/aerospace_smoke.py)
- BlenderForge plugin (host): [github.com/OpenCircuitDev/BlenderForge](https://github.com/OpenCircuitDev/BlenderForge)
