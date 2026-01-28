# DynoGator Resonant Generator: Internal Engineering Master File

**CLASSIFICATION:** INTERNAL USE ONLY – CONFIDENTIAL / TRADE SECRET (UNREDACTED)  
**AUTHORS:** Joseph R. Fross, Anne M. Lynn  
**VERSION:** 1.0 Build-Ready

---

## 1. System Architecture
The system is composed of four functionally decoupled domains:
1.  **Plasma Core Cartridge:** Ceramic-composite, hermetically sealed, replaceable.
2.  **Rotating Drum (Lung):** 33° geometric offset, concentric hollow rotor.
3.  **Inductive Stator:** Asymmetric (4-8-4-16) Differential-Inductance Current Amplification Stack (DICAS).
4.  **FROSS Safety Architecture:** Dynamic volume compliance via nitrogen-over-oil accumulators.

## 2. Core Physics
* **Base Frequency:** 43.2 Hz (Resonant).
* **Shear Ratio:** 1.166 (prevents boundary layer locking).
* **Working Fluid:** Helium (40%), Argon (40%), Nitrogen (20%).
* **PSMIC:** Electromagnetic phase advance causes spatially progressive axial compression ("toothpaste effect").

## 3. Control Electronics (FPGA Level)
* **Philosophy:** Phase-first control. Hard separation between Real-Time (FPGA) and Supervisory (PLC).
* **Fail-Safe:** All faults default to **Phase Retard + Depressurization**.
* **Phase Logic:** 8-pole quadrature phase generation with microsecond jitter tolerance.

## 4. Wiring Harness Classes
* **H1 (Safety):** Pressure, E-Stop, Tach (Shielded Twisted Pair).
* **H2 (Sensors):** Temps, Flow, EMI Probe.
* **H3 (Control):** Gate drives, Ignition enable.
* **H4 (Power):** DICAS radial output (P1) and Axial output (P2). **Physically separated conduits.**

## 5. Materials
* **Inner Tube:** Alumina or Si3N4.
* **Electrodes:** Tungsten Alloy.
* **Drum Body:** Inconel / CF-reinforced steel.
* **Stator Wire:** Oxygen-free copper (Radial), Litz copper (Axial).

*Refer to the full internal documentation for FPGA pseudocode and detailed pinouts.*
