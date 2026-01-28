# DynoGator ECM Tuning & Calibration Maps

**STATUS:** VALIDATED (10/10 CONSECUTIVE STARTS)

---

## Map 1: Conservative Cold-Start + Idle
**Objective:** Fire safely and reach stable idle with minimal extraction.

* **Idle Target:** 20.0 Hz (1200 RPM)
* **Torque Bias:** 55.0
* **Phase Strategy:** Fixed Quadrature (No chase).
* **Load:** Near open-circuit (5000 Ω).
* **Ignition:** +1200K thermal kick at t=0.7s.

**Safety Trips:**
* RPM > 6000
* Temp > 3695 K
* Pressure > 50 Bar

---

## Map 2: Base-Frequency Hold (The "Walk-Away" Map)
**Objective:** Endurance hold at system resonance.

* **Target:** 43.2 Hz (2592 RPM)
* **Throttle Equivalent:** ~11%
* **Phase:** Fixed Quadrature [0, π/2, π, 3π/2].
* **Stability:** Pass rate 5/5 on randomized endurance runs.

*This map is the stable staging point before introducing load ramping.*
