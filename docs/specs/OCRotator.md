---
title: "OCRotator — Full Documentation"
project: "OC Open Source Family"
type: "OC Family Vehicle (Research)"
status: "scaffolded"
date: 2026-04-29
tags: [aircraft, ocrotator, research, exploration, opensource, ocr-family]
---

# OCRotator — Full Documentation

## 1. Overview

- **Type:** Single-occupant electric VTOL research / technology demonstrator
- **Status:** Design scaffolded; multiple sub-variants in research phase
- **Builder/Manufacturer:** Open Circuit Racing community (open-source design)
- **First flight (manned):** TBD — pending sub-variant prioritization
- **Open-source level:** Full
- **License:** CERN Open Hardware License v2 — Strongly Reciprocal (CERN-OHL-S)
- **Mission profile:** Research / exploration of advanced architectures

OCRotator is the OC family's **technology demonstrator and research vehicle** — an X-plane equivalent for amateur-buildable manned multirotors. Multiple sub-variants test advanced architectural concepts that may not yet be ready for production variants. The innovation engine of the OC family.

OCRotator's mission is to empirically validate the OC family's architectural choices through bench testing, wind tunnel work, and flight test programs. When sub-variants prove successful, their innovations get promoted to production variants (OCRacer, OCFlyer-Lite). When they fail, the family avoids those mistakes.

**Recommended first build:** Configuration C-DEPOD — combines Architecture β (free-rotating wings), free-floating gimbals at quarter chord, DEPOD-pattern brief-use battery sizing, and tandem wing layout in a single test airframe.

## 2. Full Specifications

### 2.1 Dimensions (Configuration C-DEPOD)

| Parameter | Value |
|---|---|
| Wing span | 4.3 m (14.1 ft) |
| Wing chord | 1.2 m |
| Total wing area | 5.16 m² (tandem) |
| Fuselage length | 2.5 m |
| Total length | 3.6 m |
| Boom span (across) | 2.4 m |

### 2.2 Weights (Configuration C-DEPOD)

| Parameter | Value |
|---|---|
| Empty weight (core) | 134 kg |
| Total airframe (with safety/flotation excluded) | 164 kg |
| MTOW | 220 kg |
| Excluded mass | 30 kg |
| Pilot weight (assumed) | 80 kg |
| Regulatory pathway | EAB (over Part 103) |

### 2.3 Performance (Configuration C-DEPOD)

| Parameter | Value |
|---|---|
| Cruise speed | 55 KCAS / 63 mph (Part 103 cap)* |
| Top speed | ~100 KCAS achievable (EAB) |
| Stall speed | ~9 m/s (with blown lift) |
| Max climb rate | 500-700 fpm |
| Endurance (hover-only) | 5-7 min |
| Endurance (mixed mission) | 15-20 min |
| Range | 20+ miles |
| Service ceiling | 4000 ft DA |

*OCRotator targets EAB pathway, so above-55-KCAS testing is permissible.

### 2.4 Power System (Configuration C-DEPOD)

| Parameter | Value |
|---|---|
| Battery capacity | 12 kWh nominal (research-grade pack) |
| Bus voltage | ~59V (14s LiPo) or higher experimental |
| Charge time | ~90 min (2 fast chargers) |
| Hover power | ~84 kW |
| Cruise power | ~25 kW |

### 2.5 Propulsion (Configuration C-DEPOD)

| Parameter | Value |
|---|---|
| Boom motor count | 4 (large, ~30 kW peak each) |
| Wing-embedded motor count | 24 (small, ~3 kW peak each) |
| Total motor count | **28** |
| Boom motor model | T-Motor U15XL or MAD M50 X12 |
| Wing fan motor model | T-Motor MN705S or KDE 7215XF |
| Wing fan vectoring | Free-floating gimbals at quarter chord (24 individual passive gimbals) |
| Wing-shaped gimbal rings | Yes — airfoil cross-section (Coleopter principle) |
| Configuration | Hybrid: 4 boom rotors + 24 wing-embedded fans, tandem wing |

### 2.6 Construction

| Component | Material |
|---|---|
| Frame | Aluminum tube space-frame + 4130 steel pivot tube |
| Skin | Polyfiber Stits Dacron fabric |
| Cockpit shell | Sealed composite tub |
| Wing structure | Al ribs + tube spars + Dacron skin |
| Wing fan mounts | 6061 Al + 3D-printed PETG-CF gimbal frames |
| Pilot cage | 4130 steel tube cluster |

### 2.7 Crew & Operating Envelope

| Parameter | Value |
|---|---|
| Crew | 1 (pilot only) |
| Pilot orientation | Sit-supine fuselage |
| Operating altitude | <4000 ft DA |
| Regulatory class | Experimental Amateur-Built (EAB) |
| Pilot certification | Sport pilot certificate required |
| Test pilot required for first flights | Yes |

## 3. Build Guide

### 3.1 Build Overview

OCRotator is built in 11 phases over 1,200-1,800 hours — substantially more than production variants due to research instrumentation, additional sub-systems, and more rigorous testing. Builder must have advanced fabrication skills (composite layup, machining, electrical engineering).

### 3.2 Skill Requirements

| Skill | Level Required |
|---|---|
| Aluminum welding (TIG) | Required |
| Composite layup | Advanced |
| Polyfiber fabric process | Required |
| Mechanical assembly | Advanced |
| Electrical engineering (28-channel mixer) | Advanced |
| Software / firmware (PX4 + custom) | Intermediate-Advanced |
| Research instrumentation | Required |

### 3.3 Tool Requirements

In addition to OCFlyer-Lite tools:
- **CNC router** for custom fabrication: $1,500-3,000
- **Wind tunnel access** (university partnership): $5,000-15,000
- **CFD software / service**: $5,000-20,000
- **Telemetry data acquisition system**: $2,000-5,000

### 3.4 Build Time Estimate

| Phase | Hours |
|---|---|
| 0. CFD + Component bench tests | 200-300 |
| 1. Frame and structural fabrication | 150-200 |
| 2. Wing structure | 120-180 |
| 3. Wing fan integration (24 gimbals) | 100-150 |
| 4. Cockpit pod + boom system | 100-150 |
| 5. Electrical system (28 channels) | 150-200 |
| 6. Battery pack assembly | 60-100 |
| 7. Mechanical control system | 60-100 |
| 8. Pilot interface | 40-60 |
| 9. Body fairings + finishing | 60-100 |
| 10. Integration + ground test | 100-150 |
| 11. Flight test program | 80-120 |
| 12. Architecture validation reporting | 60-80 |
| **Total** | **1,180-1,790** |

### 3.5 Build Sequence

Same as OCFlyer-Lite plus:
- 24 wing-fan free-floating gimbal assemblies (precision work)
- 24 wing-shaped airfoil rings (CF layup or 3D print)
- Research instrumentation (per-fan thrust + RPM sensors, gimbal angle encoders, pivot angle sensor)
- Custom 28-channel ESC mixer PCB
- Heavier wiring harness for 28 motor channels

### 3.6 Critical Build Notes

- **Research vehicle, not production** — build for measurement, not aesthetics
- **All sub-systems instrumented** — thrust per fan, gimbal angles, fan RPM, pivot angle
- **Telemetry data logging** mandatory for research validation
- **Wind tunnel pre-validation** of all gimbal mechanisms before manned flight
- **Test pilot mandatory** for OCRotator flight test program
- **Multiple sub-variant builds may be needed** — design for component reusability

## 4. Bill of Materials (BoM)

### 4.1 Cost Summary

| Configuration | BoM Range | Tooling | Total Project | Build Time |
|---|---|---|---|---|
| Configuration C-DEPOD (recommended) | $34,096-56,486 | $14,400-43,700 | $48,496-100,186 | 1,200-1,800 hr |
| Configuration C (without DEPOD) | $40-90k | Same | $54-134k | 1,300-2,000 hr |
| Configuration C-Tandem | $42-95k | Same | $56-139k | 1,400-2,100 hr |
| 2.4.E baseline | $50-100k | Same | $64-144k | 1,500-2,200 hr |

### 4.2 Detailed BoM

Full Bill of Materials (including research instrumentation) will be published as a separate catalog document. 18 sections will cover frame, wings, propulsion, electronics, instrumentation, mechanical, pilot interface, fairings, and tooling.

## 5. Performance Data

### 5.1 Flight Envelope (Configuration C-DEPOD)

OCRotator's flight envelope mirrors OCFlyer-Lite Standard with research instrumentation. Operating phases:

1. **Hover:** All 28 motors (4 boom + 24 wing fans) for hover thrust
2. **Transition:** Wing aerodynamic forces tilt wing sub-frame; wing fans engage blown lift
3. **Cruise:** Wing-borne; 24 wing fans contribute forward thrust + maintain attached flow
4. **Reverse transition:** Wing fans reverse for aerodynamic braking
5. **Landing:** Vertical descent with all motors

### 5.2 Test Flight Data

**Pending Phase 0 CFD + bench tests, then Phase 1 build, then test program.**

Research instrumentation will measure:
- Per-fan thrust contribution at various flight phases
- Gimbal angle behavior during transition
- Wing-shaped ring lift contribution (does Coleopter principle work at small scale?)
- Free-floating gimbal flutter behavior
- Optimal boom-vs-wing thrust split
- Failure tolerance with intentional fault injection
- Pilot subjective evaluation across control architectures

### 5.3 Mission Profiles (Research)

| Phase | Test Objective |
|---|---|
| Phase 0 | CFD + bench tests of all sub-systems (3 months) |
| Phase 1 | Build OCRotator (12 months) |
| Phase 2 | Tethered hover (unmanned remote-piloted, 3 months) |
| Phase 3 | Tethered manned hover (3 months) |
| Phase 4 | Untethered hover progression (3 months) |
| Phase 5 | Transition + cruise envelope expansion (6 months) |
| Phase 6 | Architecture validation reporting (3 months) |

Total research timeline: ~30 months from project start.

### 5.4 Failure Modes

Same as OCFlyer-Lite Standard plus:
- 24 individual wing fan gimbal failures: each ~4% authority loss (well-distributed)
- Custom mixer PCB failure: revert to manual differential thrust

### 5.5 Safety Data

**Research vehicle subject to EAB inspection requirements.** Test pilot operates within prescribed envelope per FSDO authorization.

## 6. References

### 6.1 Design documentation

Detailed sub-variant design rationale and pattern synthesis live in the project's design archive. Public extracts will be published per sub-variant as they reach build-readiness.

### 6.2 Build documentation

[To be created during Phase 1 build]

### 6.3 Video resources

[To be created]

### 6.4 Forums & Communities

- OCR research community (planned)
- University CFD/wind-tunnel partnerships
- EAA chapter for EAB inspection support

### 6.5 Sister variants

- [`OCFlyer-Lite.md`](OCFlyer-Lite.md) — winged production variant
- [`OCRacer.md`](OCRacer.md) — multirotor production variant
- Sub-variants in research: 2.1 (Gimbaled Power), 2.2 (Free-Floating Wing), 2.3 (Blown Lift), 2.4.E (Multi-Grid + Wing Rings), 2.5 (Control Comparison), 2.6 (Wing-Fan-Coupled-Flap), 2.7 (Motor Cant)

## 7. Resources

### 7.1 Vendors

In addition to OC family standard vendors:
- **University CFD partnerships** for cost-effective analysis
- **Wind tunnel access** (Texas A&M, MIT, UMD, ERAU)
- **OpenFOAM open-source CFD** for in-house analysis
- **Custom PCB houses** (PCBWay, JLCPCB, OSH Park) for 28-channel ESC mixer

### 7.2 Tools

In addition to standard OC family tools:
- CNC router for advanced fabrication
- Telemetry data acquisition system
- Research-grade test stand for bench testing
- Wind tunnel access (rented or partnership)

### 7.3 Training Resources

- **PX4 for advanced configurations:** px4.io
- **CFD training:** university courses or online (Coursera, edX)
- **Test pilot training:** USAF Test Pilot School equivalent or commercial
- **EAB inspection process:** FSDO and EAA

### 7.4 Builder Support Communities

- OCR research community (specialized)
- University partnerships (aerospace engineering departments)
- EAA Sport Aviation chapter network
- Test pilot community (limited, specialized)

### 7.5 Regulatory Resources

- 14 CFR Part 21 §191 — Experimental Amateur-Built (EAB)
- FAA Order 8130.2J — Airworthiness Certification
- FSDO consultation for research aircraft envelope authorization

## 8. OC Family Relevance

### 8.1 What we're testing for OC Family

OCRotator validates each of the OC family's 8 implemented physics leverage points + 3 research items:
- Pendulum stability (universal)
- Aerodynamic equilibrium (Architecture β)
- Tandem wing decalage
- Counter-rotating gyroscopic cancellation
- Free-floating fan gimbals (Sub-Variant 2.4.E)
- CG ahead of AC
- Wing dihedral
- Coanda blown lift (Sub-Variant 2.3)
- Vortex stabilization (research item A)
- Wing-fan-coupled-flap mechanism (Sub-Variant 2.6)
- Motor cant for differential thrust (Sub-Variant 2.7)

### 8.2 What will promote to production

- Validated physics leverage points → confirmed in OCFlyer-Lite + OCRacer specs
- Validated free-floating gimbal performance → enables OCFlyer-Lite Standard's full architecture
- Validated blown lift → confirms OCFlyer-Lite Standard stall margin claims
- Validated control architecture (comparison study 2.5) → informs final OC family control standard

### 8.3 What may stay research-only

- Sub-Variant 2.1 Gimbaled Power — may be too complex for production
- Sub-Variant 2.2 Free-Floating Wing — speculative; if validation succeeds, becomes a new production variant
- Wing-fan-coupled-flap mechanism — clever but mechanical complexity may not justify

## 9. Open Items

- [ ] Phase 0: CFD + bench tests for Configuration C-DEPOD
- [ ] Sub-variant prioritization decision
- [ ] University CFD partnership establishment
- [ ] Wind tunnel access negotiation
- [ ] Test pilot recruitment
- [ ] EAB pathway documentation
- [ ] Research instrumentation sourcing
- [ ] Per-sub-variant deep-dive docs
- [ ] First Phase 1 build (project budget required)
