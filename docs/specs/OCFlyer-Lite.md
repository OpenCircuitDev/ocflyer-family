---
title: "OCFlyer-Lite — Full Documentation"
project: "OC Open Source Family"
type: "OC Family Vehicle"
status: "scaffolded"
date: 2026-04-29
tags: [aircraft, ocflyer-lite, winged-evtol, tandem-wing, opensource, ocr-family]
---

# OCFlyer-Lite — Full Documentation

## 1. Overview

- **Type:** Single-occupant winged eVTOL (tandem-wing tilt-body, sit-supine fuselage)
- **Status:** Design scaffolded; awaiting first prototype build
- **Builder/Manufacturer:** Open Circuit Racing community (open-source design)
- **First flight (manned):** TBD
- **Open-source level:** Full
- **License:** CERN Open Hardware License v2 — Strongly Reciprocal (CERN-OHL-S)
- **Mission profile:** Cross-country touring, sport flying, longer-distance racing

OCFlyer-Lite is the OC family's flagship winged variant — a tandem-wing tilt-body ultralight using aluminum-tube + Polyfiber Stits Dacron fabric construction, DEPOD-pattern wing fans, free-floating quarter-chord gimbals, hybrid mechanical+FCC control, and integrated cockpit-as-boat-hull amphibious capability.

OCFlyer-Lite is offered in **two sub-variants** — both are true eVTOL with vertical takeoff and landing capability. The Standard variant adds DEPOD wing fans for blown lift, reverse thrust, and short-field operation; the Bare variant achieves Part 103 strict compliance with a simpler architecture.

## 2. Full Specifications

### 2.1 Dimensions

| Parameter | Value |
|---|---|
| Wing span | 4.1 m (13.5 ft) |
| Wing chord | 1.5 m |
| Total wing area | 6 m² (Standard) / 7.5 m² (Bare) |
| Fuselage length | 2.5 m |
| Body height (cockpit canopy) | 1.0 m |
| Total length (with booms) | 3.6 m |
| Boom span (across) | 2.4 m |

### 2.2 Weights

| Parameter | Standard | Bare |
|---|---|---|
| Empty weight (core) | 109 kg | 89 kg |
| Total airframe (with safety/flotation excluded) | 140 kg | 120 kg |
| MTOW | 189 kg | 169 kg |
| Excluded mass (BRS + flotation + safety) | 31 kg | 31 kg |
| Pilot weight (assumed) | 80 kg | 80 kg |
| Empty weight margin under Part 103 cap (115 kg) | 6 kg | 26 kg |

### 2.3 Performance

| Parameter | Standard | Bare |
|---|---|---|
| Cruise speed | 55 KCAS / 63 mph | 55 KCAS / 63 mph |
| Top speed (EAB) | ~90 KCAS achievable | ~70 KCAS achievable |
| Stall speed (with blown lift) | ~9 m/s (18 kt) | ~12 m/s (24 kt) |
| Max climb rate | 500 fpm | 450 fpm |
| Endurance (mixed mission) | 22 min | 20 min |
| Range | 22 mi | 18 mi |
| Service ceiling | 4000 ft DA | 4000 ft DA |
| Wind tolerance | 21 kts | 19 kts |

### 2.4 Power System

| Parameter | Value |
|---|---|
| Battery capacity | 8 kWh nominal |
| Battery cells | 56 (14s4p Molicel P50B) — 2 wing-distributed packs |
| Bus voltage | ~59V (14s LiPo) |
| Charge time (fast) | 75 min (2 fast chargers) |
| Hover power | ~75 kW |
| Cruise power | ~7 kW (wing-borne efficiency) |
| Mission energy use | ~5.13 kWh per 22-min mixed mission |

### 2.5 Propulsion

| Parameter | Standard | Bare |
|---|---|---|
| Main motor count | 8 | 8 |
| Main motor model | T-Motor U13II Pro KV80 | T-Motor U13II Pro KV80 |
| Main motor power (peak) | 12 kW | 12 kW |
| Main propellers | 22" CF (4 CW + 4 CCW) | 22" CF (4 CW + 4 CCW) |
| DEPOD wing fan count | 8 | 0 |
| DEPOD wing fan model | T-Motor MN705S | n/a |
| DEPOD wing fan power | 5 kW each | n/a |
| Configuration | Tandem wing + 8 main + 8 wing fans | Tandem wing + 8 main only |
| Vectoring | Free-floating gimbals on wing fans | None |

### 2.6 Construction

| Component | Material |
|---|---|
| Frame | 6061-T6 aluminum tube, TIG-welded cluster joints |
| Skin | Polyfiber Stits Dacron fabric, heat-shrunk |
| Cockpit shell | Sealed CF + foam-cored composite tub (boat hull) |
| Wing structure | 6061-T6 spar + ribs + Dacron skin |
| Pilot cage | 4130 steel tube cluster |
| Motor mounts | Send-Cut-Send 6061-T6 Al plate |
| Body fairings | Polyfiber Stits Dacron over Al frame |
| Pivot bearing | SKF 7210 BECBP angular contact (Architecture β) |

### 2.7 Crew & Operating Envelope

| Parameter | Value |
|---|---|
| Crew | 1 (pilot only) |
| Pilot orientation | Sit-supine fuselage; pilot stays upright (Architecture β — wings rotate, fuselage fixed) |
| Operating altitude | <4000 ft Density Altitude |
| Operating temperature | -5°C to 33°C |
| Operating surfaces | Land (turf, asphalt) + WATER (cockpit-as-boat-hull) |
| Regulatory class | FAR Part 103 strict |
| Pilot certification | None (Part 103) — sport pilot recommended for transition training |

## 3. Build Guide

### 3.1 Build Overview

OCFlyer-Lite is built in 10 phases over 500-800 hours. The Standard variant requires more time due to DEPOD wing fan integration; the Bare variant is simpler. All builders need maker-space access plus modest machine shop capability.

### 3.2 Skill Requirements

| Skill | Level Required |
|---|---|
| Aluminum tube TIG welding | Recommended (or subcontract) |
| Composite layup (CF cockpit shell) | Intermediate |
| Polyfiber fabric process | Required (3-4 day class via EAA) |
| Mechanical assembly | Intermediate |
| Electrical wiring + soldering | Intermediate |
| PX4 software configuration | Basic |
| Bowden cable installation | Basic |

### 3.3 Tool Requirements

| Tool | Cost | Required For |
|---|---|---|
| TIG welder | $1,500-3,000 | Frame welding |
| 3D printer | $400-700 | Brackets, gimbal frames |
| Polyfiber Stits process kit | $300-500 | Fabric covering |
| Heat gun + iron | $80-150 | Polyfiber heat-shrinking |
| Drill press + hand tools | $400-650 | General assembly |
| Soldering iron | $80-150 | Wire harness |
| Multimeter + oscilloscope | $300-500 | Electrical testing |
| Composite layup tools (squeegees, brushes) | $50-100 | Cockpit shell |

### 3.4 Build Time Estimate

| Phase | Standard (hr) | Bare (hr) |
|---|---|---|
| 1. Frame fabrication | 100-150 | 100-130 |
| 2. Wing structural | 80-120 | 80-100 |
| 3. Wing fan mounting (Standard only) | 40-60 | 0 |
| 4. Cockpit pod construction | 60-80 | 60-80 |
| 5. Electrical assembly | 60-100 | 50-80 |
| 6. Mechanical control system (Bowden cables) | 40-60 | 40-60 |
| 7. Pilot interface | 30-50 | 30-50 |
| 8. Body covering (Polyfiber) | 60-100 | 60-100 |
| 9. Integration + ground test | 60-100 | 50-80 |
| 10. Flight test program | 40-60 | 40-60 |
| **Total** | **570-880** | **510-740** |

### 3.5 Build Sequence

1. **Frame:** TIG-weld aluminum tube space-frame; fabricate cluster joints
2. **Roll cage + pivot:** Integrate pivot tube into roll cage structure (Architecture β)
3. **Wings:** Build front and rear wings with Al spar + ribs + leading/trailing edge structure
4. **Wing fans (Standard only):** Mount 8 DEPOD wing fans at quarter chord with free-floating gimbals
5. **Cockpit pod:** Mold sealed CF tub; integrate flotation foam; install drainage scuppers and canopy
6. **Pilot cage:** 4130 steel cluster joints integrated to cockpit pod
7. **Electrical:** Battery pack assembly, ESC mounting, FCC + mixing PCB integration, harness routing
8. **Mechanical control:** Bowden cables for 4 large elevons + 1 rudder
9. **Pilot interface:** Stick + collective + pedals + harness + display
10. **Body covering:** Polyfiber Stits process — heat-shrink Dacron fabric; prime + topcoat
11. **Integration + test:** FCC tuning, tethered hover, ground tests, flight test program

### 3.6 Critical Build Notes

- **Architecture β (wings pivot relative to fuselage)** is novel — pivot must be precisely aligned and load-tested
- **Free-floating gimbals must be flutter-tested** in wind tunnel before manned flight (Standard variant)
- **Wing decalage angle** of ~2° between front and rear wings is critical for pitch stability
- **Wing dihedral** of 3° provides passive roll stability
- **Counter-rotating prop pairs** matched correctly (4 CW + 4 CCW)
- **Battery thermal management** in sealed cockpit — passive convection adequate for 22-min flight
- **First flight by qualified test pilot only** — Architecture C (free-rotating body) requires aerodynamic equilibrium expertise

## 4. Bill of Materials (BoM)

### 4.1 Cost Summary

| Variant | Total BoM | Tooling | Total Project | Build Time |
|---|---|---|---|---|
| Bare | $19,025–30,516 | $2,770-5,130 | $21,795–35,646 | 510-740 hr |
| Standard | $22,985–37,156 | $2,770-5,130 | $25,755–42,286 | 570-880 hr |

### 4.2 Detailed BoM

Full Bill of Materials will be published as a separate catalog document once vendor pricing is locked. 19 sections cover all components (frame, wings, motors, electrical, cockpit, safety, fairings, fasteners, tooling).

## 5. Performance Data

### 5.1 Flight Envelope

OCFlyer-Lite operates in three distinct phases:

1. **Hover (vertical):** All 8 main motors at hover thrust, wing fans engaged for boost (Standard) or inactive (Bare)
2. **Transition (~30 sec):** Pilot pulls back on elevator → wing aerodynamic forces tilt the wing sub-frame forward → vehicle accelerates forward → wing builds lift
3. **Cruise (wing-borne):** Wings horizontal, main motors at low cruise thrust, vehicle stable on wing-borne lift

The **free-rotating wing sub-frame** finds aerodynamic equilibrium passively — pilot commands wing AoA via elevator, and aerodynamic forces handle the actual rotation.

### 5.2 Test Flight Data

**Pending first prototype build.**

### 5.3 Mission Profiles

| Mission | Standard | Bare |
|---|---|---|
| Short flight (<5 min, vertical only) | ✓ | ✓ |
| 22-min mixed mission (hover + cruise) | ✓ | ✓ |
| Cross-country touring (within range) | ✓ | ✓ |
| Short-field operation (paved area) | ✓ blown lift extends margin | ✓ |
| Water-base operation | ✓ | ✓ |
| Closed-course racing | ✓ | ✓ (slower stall but Part 103 compliant) |

### 5.4 Failure Modes

| Failure | Probability | Consequence | Mitigation |
|---|---|---|---|
| Single main motor fails | Medium | 13% thrust loss; FCC + remaining compensate | Distributed propulsion; FCC mixing |
| Single wing fan fails (Standard) | Low | 12.5% DEPOD loss; minimal impact | Free-floating gimbal allows recovery |
| Free-floating gimbal flutter | Low | Resonance; possible structural damage | Wind tunnel validation; damper design |
| Pivot bearing seizure | Very Low | Wing locked at last position; partial control | Pre-flight inspection; periodic bearing replacement |
| FCC failure | Low | Stability augmentation lost; pilot maintains direct mech | Hybrid mech + FCC architecture |
| Battery thermal runaway | Very Low | Fire risk | Wing-distributed packs limit propagation; auto-deploy fire suppression |
| Stall during transition | Possible | Loss of lift; possible spin | Blown lift mitigation (Standard); pilot training; BRS as backup |
| Pilot incapacitation | Medium | Loss of control | BRS deployment |

### 5.5 Safety Data

**Pending operational validation.**

## 6. References

### 6.1 Design documentation

Detailed design rationale, technology trade studies, and pattern synthesis live in the project's design archive. Public extracts will be published alongside first-prototype milestones.

### 6.2 Build documentation

[To be created — pending first prototype build]

### 6.3 Video resources

[To be created]

### 6.4 Forums & communities

- OCR builder community Discord (planned)
- EAA chapter affiliation (planned)
- Polyfiber Stits process community

### 6.5 Sister variants

- [`OCRacer.md`](OCRacer.md) — multirotor variant
- [`OCRotator.md`](OCRotator.md) — research / technology demonstrator

## 7. Resources

### 7.1 Vendors

- Polyfiber Direct (polyfiber.com) — fabric covering system
- Stewart Systems — alternative fabric system
- Aircraft Spruce (aircraftspruce.com) — Bowden cables, hardware
- Easy Composites (easycomposites.co.uk) — CF supplies for cockpit shell
- Kinetrol — rotary dampers
- SKF — bearings
- (See OCRacer for additional shared-vendor list)

### 7.2 Tools

- TIG welder
- 3D printer
- Polyfiber Stits process kit
- Heat gun + iron
- Composite layup tools

### 7.3 Training Resources

- **PX4 documentation:** px4.io
- **Polyfiber Procedure Manual:** polyfiber.com/manual
- **EAA Sport Pilot Resources:** eaa.org/sport-pilot
- Hang glider / trike pilot training (Architecture C transition relevant)

### 7.4 Builder Support Communities

- OCR Discord (planned)
- EAA Sport Aviation chapter network
- Polyfiber/Stits builder community

### 7.5 Regulatory Resources

- 14 CFR Part 103 — Ultralight Vehicles
- FAA AC 103-7 — Ultralight Vehicle guidance
- FSDO consultation for safety device exclusion claim

## 8. OC Family Relevance

### 8.1 What we've adopted from prior art

- **Tandem wing layout** — proven in tilt-body manned eVTOL
- **8 main motors** — distributed propulsion redundancy
- **DEPOD pattern** — distributed electric propulsion over wings for blown lift
- **Brief-use battery sizing** — DEPOD principle (high power for short duration)
- **Blown lift** — Coanda effect for stall margin
- **Aluminum tube + Dacron fabric** — Aerolite / Quicksilver ultralight tradition
- **Counter-rotating motor pairs** — gyroscopic cancellation, industry standard
- **PX4 flight stack** — open-source aerospace standard

### 8.2 What we've improved

- **Free-floating gimbals at quarter chord** — novel; no production precedent at this scale
- **Architecture β (wings pivot from fuselage)** — pilot stays upright while wings rotate
- **Cockpit-as-boat-hull amphibious** capability
- **Hybrid mechanical + FCC augmentation** vs pure fly-by-wire
- **Open-source license** (CERN-OHL-S)
- **Builder-accessible cost** — targets the $25-50k maker-space level
- **Wing-shaped gimbal rings** — Coleopter-principle integration

### 8.3 What we've rejected

- **Powered tilt actuator** — free-rotating body instead (saves 4 kg + failure mode)
- **Pure FBW control** — hybrid with mechanical primary (fail-safe)
- **Carbon fiber primary structure** — aluminum + fabric for builder accessibility
- **Proprietary closed system** — open-source instead

## 9. Open Items

- [ ] First prototype build
- [ ] CFD validation of Architecture β aerodynamic equilibrium
- [ ] Wind tunnel test of free-floating gimbal flutter
- [ ] Wind tunnel test of blown lift (Standard variant)
- [ ] First manned flight test program
- [ ] Photo/rendering creation
- [ ] BoM verification with current vendor pricing
- [ ] Builder support framework activation
- [ ] FSDO consultation for safety device exclusion claim
- [ ] Pilot training pathway design (hang-glider-style elevator command)
