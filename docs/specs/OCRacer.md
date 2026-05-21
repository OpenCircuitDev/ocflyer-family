---
title: "OCRacer — Full Documentation"
project: "OC Open Source Family"
type: "OC Family Vehicle"
status: "scaffolded"
date: 2026-04-29
tags: [aircraft, ocracer, multirotor, racing, opensource, ocr-family]
---

# OCRacer — Full Documentation

## 1. Overview

- **Type:** Single-occupant electric VTOL multirotor (sit-inside cockpit, no wings)
- **Status:** Design scaffolded; awaiting first prototype build
- **Builder/Manufacturer:** Open Circuit Racing community (open-source design)
- **First flight (manned):** TBD — pending first builder
- **Open-source level:** Full
- **License:** CERN Open Hardware License v2 — Strongly Reciprocal (CERN-OHL-S)
- **Mission profile:** Closed-course racing, water-base operation, short-range urban hopping

OCRacer is the OC family's multirotor variant — a pure VTOL aircraft with sit-inside cockpit and integrated boat-hull amphibious capability. Three tiers (Hobby, Prosumer, Mod) scale motor count, battery capacity, and performance for different builder skill levels and budgets. Designed for FAR Part 103 compliance with safety-device exclusions.

OCRacer is the **simplest viable eVTOL** in the OC family — the entry point for new builders, racing in closed courses, or short-range operations. It applies a subset of the OC family's 8 physics leverage points (without wings) and relies more on active FCC stabilization than the winged variants.

## 2. Full Specifications

### 2.1 Dimensions

| Parameter | Hobby | Prosumer | Mod |
|---|---|---|---|
| Length | ~2.5 m | ~3.0 m | ~3.5 m |
| Width | ~2.0 m | ~2.5 m | ~3.0 m |
| Height | ~1.0 m | ~1.0 m | ~1.0 m |
| Footprint (with safety clearance) | 30 ft × 15 ft | 35 ft × 18 ft | 40 ft × 20 ft |
| Cockpit pod dimensions | ~1.8 m × 0.7 m × 0.9 m | Same | Same |

### 2.2 Weights

| Parameter | Hobby | Prosumer | Mod (race) |
|---|---|---|---|
| Empty weight (core) | 102 kg | 114 kg | 130 kg |
| Total airframe (with safety/flotation excluded) | 125 kg | 142 kg | 162 kg |
| MTOW | 183 kg | 196 kg | 210 kg |
| Excluded mass (BRS + flotation + safety) | 23 kg | 28 kg | 32 kg |
| Pilot weight (assumed) | 80 kg | 80 kg | 80 kg |

### 2.3 Performance

| Parameter | Hobby | Prosumer | Mod |
|---|---|---|---|
| Top speed | 30 KCAS | 55 KCAS (Part 103 cap) | 55 / EAB unlimited |
| Stall speed | n/a (multirotor) | n/a | n/a |
| Max climb rate | ~400 fpm | ~500 fpm | ~700 fpm |
| Hover endurance | 8 min | 13 min | 18 min |
| Range | ~3 mi | ~5 mi | ~8 mi |
| Service ceiling | 1500 ft | 4000 ft | 4000 ft |
| Wind tolerance | 15 kts | 21 kts | 21 kts |

### 2.4 Power System

| Parameter | Hobby | Prosumer | Mod |
|---|---|---|---|
| Battery capacity | 4 kWh | 7.5 kWh | 15 kWh |
| Battery cells | 60 (14s4p Molicel P50B) | 96 (14s7p Molicel P50B) | 192 (14s14p Molicel P50B) |
| Bus voltage | ~59V (14s LiPo) | ~59V | ~59V |
| Charge time (fast) | ~50 min | ~75 min | ~90 min |
| Hover power | ~65 kW | ~73 kW | ~82 kW |

### 2.5 Propulsion

| Parameter | Hobby | Prosumer | Mod |
|---|---|---|---|
| Motor count | 8 | 12 | 16 |
| Motor model | T-Motor MN705S | T-Motor U13II Pro | MAD M50 X12 |
| Motor power (peak) | 5 kW | 12 kW | 14 kW |
| Propeller diameter | 18" | 22" | 26" |
| Counter-rotation | 4 CW + 4 CCW | 6 CW + 6 CCW | 8 CW + 8 CCW |
| Configuration | Octocopter X | Dodecacopter | Hexadecacopter |
| Vectoring | None — fixed orientation | Fixed | Fixed |

### 2.6 Construction

| Component | Material |
|---|---|
| Frame | Aluminum extrusion (8020/Misumi) + CF tube booms + 3D-printed brackets |
| Cockpit shell | Sealed CF + foam-cored composite tub OR Al + Polyfiber Dacron |
| Pilot cage | 4130 steel tube cluster joints (welded) |
| Motor mounts | 6061-T6 Al (Send-Cut-Send) |
| Body fairings | CF or 3D-printed PETG panels |

### 2.7 Crew & Operating Envelope

| Parameter | Value |
|---|---|
| Crew | 1 (pilot only) |
| Pilot orientation | Sit-inside cockpit, semi-reclined |
| Operating altitude | <4000 ft Density Altitude |
| Operating temperature | -5°C to 33°C |
| Operating surfaces | Land (turf, asphalt) + WATER (cockpit-as-boat-hull) |
| Regulatory class | FAR Part 103 strict (Hobby, Prosumer); EAB (Mod) |
| Pilot certification | None (Part 103) for Hobby/Prosumer; Sport pilot for Mod |

## 3. Build Guide

### 3.1 Build Overview

OCRacer is built in 11 phases over 400-1000 hours depending on tier. The Hobby tier targets maker-space-equipped builders; Prosumer and Mod require additional fabrication capability (small machine shop, advanced composites). All tiers use the same core architecture; differences are scale (motors, battery, motor mounts).

### 3.2 Skill Requirements

| Skill | Hobby | Prosumer | Mod |
|---|---|---|---|
| Aluminum welding (TIG) | Optional (subcontract) | Recommended | Required |
| Composite layup | Basic | Intermediate | Advanced |
| Electrical wiring | Intermediate | Intermediate | Advanced |
| Soldering | Basic | Intermediate | Advanced |
| Mechanical assembly | Basic | Intermediate | Advanced |
| Software (PX4) | Basic | Intermediate | Advanced |

### 3.3 Tool Requirements

| Tool | Cost | Required For |
|---|---|---|
| TIG welder | $1,500-3,000 (or rent) | Frame welding |
| 3D printer (consumer FDM) | $400-700 | Brackets, gimbal frames |
| Drill press | $300-500 | Hole drilling |
| Hand tools (drill, vise, etc.) | $100-150 | General assembly |
| Soldering iron + station | $80-150 | Wire harness |
| Multimeter + oscilloscope | $300-500 | ESC + FCC testing |
| Heat gun (Polyfiber if used) | $40-80 | Fabric covering (optional variant) |

### 3.4 Build Time Estimate

| Phase | Hobby (hr) | Prosumer (hr) | Mod (hr) |
|---|---|---|---|
| 1. Frame fabrication | 60-80 | 80-100 | 100-150 |
| 2. Cockpit shell construction | 80-120 | 80-120 | 100-150 |
| 3. Pilot cage integration | 30-40 | 30-40 | 30-40 |
| 4. Battery pack assembly | 30-50 | 40-60 | 60-100 |
| 5. Electrical system installation | 60-80 | 80-100 | 100-130 |
| 6. Motor mounting + ESC integration | 30-50 | 40-60 | 50-80 |
| 7. Pilot interface | 30-50 | 30-50 | 30-50 |
| 8. BRS + safety integration | 30-40 | 30-40 | 40-50 |
| 9. Body fairings + finishing | 40-60 | 40-60 | 50-80 |
| 10. Integration + ground test | 40-60 | 40-80 | 60-100 |
| 11. Flight test program | 30-50 | 30-60 | 50-80 |
| **Total** | **460-580** | **520-770** | **670-1010** |

### 3.5 Build Sequence

1. **Frame fabrication**: TIG-weld aluminum extrusion structure; CNC-cut Al hardpoints; CF tube booms attach via 3D-printed brackets
2. **Cockpit pod**: Mold composite tub OR build Al frame + Polyfiber fabric; integrate foam-fill flotation; install drainage scuppers
3. **Pilot cage**: 4130 steel roll structure welded and bolted to cockpit pod
4. **Battery**: Build Li-ion pack from Molicel P50B cells + nickel strip + BMS; encase in fire-resistant enclosure
5. **Electrical**: Install ESCs, FCC (PX4), wiring harness, connectors
6. **Motors**: Mount motors to boom tips; install propellers; verify counter-rotation pairs
7. **Pilot interface**: Stick + collective + pedals + harness + display + controls
8. **Safety**: BRS mounted at frame CG; deployable energy-absorbing seat; auto-deploy fire suppression
9. **Body fairings**: Cosmetic panels (CF or 3D-printed)
10. **Integration**: Power-on, FCC tuning, tethered hover, ground tests
11. **Flight test**: Tethered → free hover → cruise → full envelope (with test pilot)

### 3.6 Critical Build Notes

- **Counter-rotating prop pairs are critical** — verify CW vs CCW props matched before flight
- **Battery management**: Molicel P50B cells require careful BMS configuration for 14s
- **Hull seal integrity**: Cockpit pod must be water-tight before water operations
- **Motor mount torque**: Re-torque after 25 hours of operation
- **First flight by qualified test pilot only** — Manned multirotor first flights are high-risk

## 4. Bill of Materials (BoM)

### 4.1 Cost Summary

| Tier | Total BoM | Tooling | Total Project | Build Time |
|---|---|---|---|---|
| Hobby | $12,537–21,934 | $2,680-5,000 | $15,217–26,934 | 400-500 hr |
| Prosumer | $18,897–30,454 | $2,680-5,000 | $21,577–35,454 | 500-700 hr |
| Mod (race) | $28,240–45,000 | $2,680-5,000 | $30,920–50,000 | 700-1000 hr |

### 4.2 Detailed BoM

Full Bill of Materials will be published as a separate catalog document once vendor pricing is locked. 14 sections will cover frame, cockpit, propulsion, battery, electronics, pilot cage + safety, fairings, hardware, and tooling.

## 5. Performance Data

### 5.1 Flight Envelope

OCRacer operates in pure VTOL mode — vertical takeoff, hover, vertical landing. No wing-borne flight. Forward translation via differential thrust + aerodynamic coupling (modest).

**Operating phases:**
1. Takeoff: vertical via main motors
2. Hover: maintained by FCC + main motors
3. Forward flight: differential thrust commands tilt; vehicle flies forward with body slightly nose-down
4. Maneuver: differential thrust + counter-rotating yaw
5. Landing: vertical descent at controlled rate

### 5.2 Test Flight Data

**Pending first prototype build.** Initial validation tests will document:
- Hover stability
- Differential thrust response
- Battery discharge curves
- Motor temperature profiles
- Failure mode behavior

### 5.3 Mission Profiles

| Mission | Description | Tier Recommended |
|---|---|---|
| Closed-course racing | Sport pilot competition | Prosumer or Mod |
| Water-base launch | Operate from lake/harbor | All tiers |
| Urban hopping | Short A-to-B flights (1-3 mi) | Prosumer |
| Sport flying | Recreational hover | Hobby |
| Race series mod class | Performance-optimized | Mod |

### 5.4 Failure Modes

| Failure | Probability | Consequence | Mitigation |
|---|---|---|---|
| Single motor fails | Medium | 8-13% thrust loss; FCC + remaining motors compensate | ESC monitoring; pre-flight motor test |
| Single ESC fails | Low | Same as motor fail | Multi-source ESC inventory |
| FCC failure | Low | Loss of stability augmentation; pilot has direct mech control | Hybrid mech + FCC architecture; mechanical fallback |
| Battery thermal runaway | Very Low | Fire risk | Fire-resistant enclosure + auto-deploy fire suppression |
| Pilot incapacitation | Medium | Loss of control | BRS deployment |
| Total electrical failure | Very Low | All motors stop | BRS deployment |
| Hull breach (water ops) | Low | Vehicle takes on water | Foam-filled flotation reserve; quick exit by pilot |

### 5.5 Safety Data

**Pending operational data.** Will be documented after first prototype completes test program.

## 6. References

### 6.1 Design documentation

Detailed design rationale, technology trade studies, and pattern synthesis live in the project's design archive. Public extracts will be published alongside first-prototype milestones.

### 6.2 Build documentation

[To be created — pending first prototype build]

### 6.3 Video resources

[To be created — pending first prototype build]

### 6.4 Forums & Communities

- OCR builder community Discord (planned)
- EAA chapter affiliation (planned)

### 6.5 Sister variants

- [`OCFlyer-Lite.md`](OCFlyer-Lite.md) — winged variant
- [`OCRotator.md`](OCRotator.md) — research / technology demonstrator

## 7. Resources

### 7.1 Vendors

| Vendor | Specialization | Web |
|---|---|---|
| T-Motor | Drone motors + ESCs | tmotor.com |
| MAD | Drone motors | mad-motor.com |
| KDE Direct | Drone motors | kdedirect.com |
| Send Cut Send | Aluminum CNC | sendcutsend.com |
| Misumi | Aluminum extrusion | us.misumi-ec.com |
| McMaster-Carr | Hardware | mcmaster.com |
| DragonPlate | CF tubes | dragonplate.com |
| Battery Hookup | Battery cells | batteryhookup.com |
| Vruzend | Battery construction tools | vruzend.com |
| BRS Aviation | Ballistic parachute | brsaerospace.com |
| Cube Pilot | Flight controller | cubepilot.com |
| Mouser/Digikey | Electronics | mouser.com |

### 7.2 Tools

- TIG welder (rent or buy ~$1,500-3,000)
- 3D printer (consumer FDM ~$400-700)
- Drill press, hand tools, multimeter
- Polyfiber Stits process kit (if using fabric variant)

### 7.3 Training Resources

- **PX4 documentation:** px4.io
- **EAA Sport Pilot Resources:** eaa.org/sport-pilot
- **Multirotor pilot training:** Local sport-pilot CFI affiliated with EAA

### 7.4 Builder Support Communities

- OCR Discord (planned launch)
- EAA chapter affiliation
- DIY drone forums

### 7.5 Regulatory Resources

- 14 CFR Part 103 — Ultralight Vehicles
- FAA AC 103-7 — Ultralight Vehicle guidance
- FSDO consultation for amphibious safety claim

## 8. OC Family Relevance

### 8.1 What we've adopted from prior art

- 8-motor multirotor architecture — DIY manned multirotor tradition
- Aluminum extrusion frame — accessible to maker-space builders
- PX4 open-source flight stack — community-validated
- Hardware redundancy — distributed propulsion principle
- Counter-rotating motor pairs — industry standard

### 8.2 What we've improved

- Cockpit-as-boat-hull amphibious capability (novel at this scale)
- Multi-tier scaling (Hobby / Prosumer / Mod) for different builder skill+budget levels
- Multi-source backup vendors in BoM (single-vendor outages don't stall a build)
- Detailed pivot mechanism documentation
- Open-source license clarity (CERN-OHL-S)
- Safety device exclusion claim documentation

### 8.3 What we've rejected

- Continuous tilt-rotor architecture (pure multirotor for OCRacer simplicity)
- Wings (OCFlyer-Lite is the winged variant; OCRacer is multirotor only)
- Hybrid power (pure electric)
- Bi-axial powered gimbals (over-engineered for production multirotor)

## 9. Open Items

- [ ] First prototype build (pending builder)
- [ ] First manned flight (pending prototype)
- [ ] Document actual test flight data
- [ ] Photo/rendering creation
- [ ] BoM verification with current vendor pricing
- [ ] Builder support framework activation
- [ ] EAB pathway documentation for Mod tier
- [ ] Race series rules integration
