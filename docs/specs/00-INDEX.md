---
title: "O.C. Flyer Family — Vehicle Index"
project: "OC Open Source Family"
type: "Master Index"
status: "scaffolded"
date: 2026-04-29
tags: [aircraft, ocfamily, index]
---

# O.C. Flyer Family — Vehicle Index

Three single-occupant open-source ultralight eVTOL aircraft sharing a common cockpit pod, motor module, and 4130 pilot cage. All released under CERN-OHL-S v2.

## Family vehicles

| Aircraft | Type | Status | Spec |
|---|---|---|---|
| **OCFlyer-Lite Bare** | Tandem-wing tilt-body eVTOL, 8 main motors, no DEPOD wing fans | Scaffolded | [`OCFlyer-Lite.md`](OCFlyer-Lite.md) |
| **OCFlyer-Lite Standard** | Bare + 8 DEPOD wing fans + free-floating gimbals | Scaffolded | [`OCFlyer-Lite.md`](OCFlyer-Lite.md) (same doc) |
| **OCRacer Hobby** | Octocopter X, 8× T-Motor MN705S | Scaffolded | [`OCRacer.md`](OCRacer.md) |
| **OCRacer Prosumer** | Dodecacopter, 12× T-Motor U13II Pro | Scaffolded | [`OCRacer.md`](OCRacer.md) |
| **OCRacer Mod** | Hexadecacopter (EAB), 16× MAD M50 X12 | Scaffolded | [`OCRacer.md`](OCRacer.md) |
| **OCRotator** | Research / technology demonstrator | Scaffolded (multiple sub-variants) | [`OCRotator.md`](OCRotator.md) |

## Design + implementation

- **Blender modeling design** — [`blender-design.md`](blender-design.md). 5-tool aerospace extension + collection-per-vehicle .blend layout + linked-data reuse.
- **Blender implementation plan** — [`../plans/blender-implementation.md`](../plans/blender-implementation.md). Step-by-step Phase 1 (OCFlyer-Lite Bare) build.

## Family progression

| Phase | Vehicle | New components | Reused components |
|---|---|---|---|
| 1 | OCFlyer-Lite Bare | Fuselage pod, boom frame, motor pod, tandem wings, pilot cage, canopy, pivot bearing | (base) |
| 1.5 | OCFlyer-Lite Standard | DEPOD wing fan unit (×8) | Everything else from Bare (linked) |
| 2 | OCRacer | Reshape boom frame for octo/dodeca/hexadeca | Fuselage, pilot cage, motor pod template, canopy |
| 3 | OCRotator | Per-research-config additions | Variable per sub-variant |

## Status legend

- **Scaffolded** — initial design + specs complete, awaiting first prototype build
- **In-progress** — content actively being developed
- **Validated** — first prototype flying, design proven
- **Production** — open builder community shipping units

## Documentation conventions

Each vehicle doc follows a consistent 9-section structure:

1. Overview
2. Full Specifications (dimensions / weights / performance / power / propulsion / construction / envelope)
3. Build Guide (overview / skills / tools / time / sequence / critical notes)
4. Bill of Materials (cost summary; full BoM in separate catalog where applicable)
5. Performance Data (flight envelope / test data / missions / failure modes / safety)
6. References
7. Resources (vendors / tools / training / community / regulatory)
8. OC Family Relevance (what we adopted / improved / rejected)
9. Open Items

## License

All designs and documentation in this repository are released under the [CERN Open Hardware Licence v2 — Strongly Reciprocal](../../LICENSE) (CERN-OHL-S-2.0). Strong reciprocity means modifications + derivatives flow back under the same license.
