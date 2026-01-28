import numpy as np
import matplotlib.pyplot as plt
from dataclasses import dataclass

# ==========================================
# CONFIGURATION & PHYSICAL CONSTANTS
# ==========================================

@dataclass
class SystemConfig:
    # --- Architecture Constants ---
    BASE_FREQ: float = 43.2  # Hz
    SHEAR_RATIO: float = 1.166
    OFFSET_ANGLE_DEG: float = 33.0
    
    # --- Dimensions & Mass ---
    ROTOR_MOI: float = 2.5       # kg*m^2
    PLASMA_VOL: float = 0.05     # m^3
    VESSEL_AREA: float = 1.2     # m^2
    
    # --- Electromagnetic ---
    B_FIELD_MAX: float = 2.5     # Tesla
    
    # --- Thermodynamics (FROSS) ---
    INITIAL_PRESSURE: float = 101325 # Pa
    COOLANT_TEMP: float = 300        # K
    HEAT_TRANSFER_COEFF: float = 450 # W/(m^2 K)
    
    # --- Plasma Properties ---
    GAS_MASS: float = 0.01       # kg
    SPECIFIC_HEAT_CV: float = 3100 # J/(kg K)
    
    # --- Material Limits ---
    MAX_TEMP_ELECTRODE: float = 3695.0 # Kelvin (Tungsten limit)
    MAX_PRESSURE_VESSEL: float = 5.0e6 # Pa (50 Bar limit)
    
class SimulationState:
    def __init__(self):
        self.history = {
            'time': [], 'rpm': [], 'temp_core': [], 'pressure': [],
            'power_elec': [], 'power_thermal': [], 'status': []
        }
        self.failed = False
        self.fail_reason = ""

# ==========================================
# PHYSICS ENGINE
# ==========================================

def plasma_conductivity(temp_k, pressure_pa):
    if temp_k < 3000:
        return 1e-5 
    sigma = 1.5e-3 * (temp_k ** 1.5)
    return min(sigma, 20000.0) 

def calculate_derivatives(t, y, config, inputs):
    theta, omega, temp, pressure = y
    phase_advance = inputs['phase_advance']
    drive_torque = inputs['drive_torque']
    load_resistance = inputs['load_resistance']
    
    # MHD / PSMIC
    psmic_factor = 1.0 + 0.2 * np.sin(phase_advance) 
    b_eff = config.B_FIELD_MAX * psmic_factor
    v_plasma = omega * config.SHEAR_RATIO * 0.5 
    
    induced_voltage = v_plasma * b_eff * 10.0 
    current = induced_voltage / (load_resistance + 0.1) 
    
    power_extracted = current * induced_voltage
    torque_em_drag = (current * b_eff * 0.1) * psmic_factor
    
    # Thermodynamics
    q_joule = current**2 * 0.1 
    q_viscous = 0.05 * omega**2 
    h_dynamic = config.HEAT_TRANSFER_COEFF * (1 + (pressure/1e5)) * (1 + omega/100)
    q_cooling = h_dynamic * config.VESSEL_AREA * (temp - config.COOLANT_TEMP)
    
    d_temp_dt = (q_joule + q_viscous - q_cooling - power_extracted) / (config.GAS_MASS * config.SPECIFIC_HEAT_CV)
    
    # Pressure (FROSS Compliance)
    target_pressure = (config.GAS_MASS * 208 * temp) / config.PLASMA_VOL 
    d_pressure_dt = 10.0 * (target_pressure - pressure) # Accumulator lag
    
    # Mechanics
    torque_friction = 0.01 * omega
    d_omega_dt = (drive_torque - torque_em_drag - torque_friction) / config.ROTOR_MOI
    
    return [omega, d_omega_dt, d_temp_dt, d_pressure_dt], power_extracted, q_cooling

# ==========================================
# RUNNER
# ==========================================

def run_simulation(duration_sec=4.0):
    print("--- INITIALIZING DYNOGATOR DIGITAL TWIN ---")
    config = SystemConfig()
    sim_state = SimulationState()
    y = [0.0, 0.0, 300.0, config.INITIAL_PRESSURE] 
    dt = 0.001 
    time_points = np.arange(0, duration_sec, dt)
    
    for t in time_points:
        if sim_state.failed: break
            
        rpm = y[1] * 9.5493
        
        # State Machine (ECM)
        if t < 0.5:
            mode = "SPINUP"
            drive_torque = 50.0; load_res = 1000.0; phase_cmd = 0.0
        elif t < 1.0:
            mode = "IGNITION"
            if y[2] < 5000: y[2] += 200 # Spark
            drive_torque = 20.0; load_res = 1000.0; phase_cmd = 0.0
        else:
            mode = "RUN"
            target_rpm = config.BASE_FREQ * 60
            error = target_rpm - rpm
            drive_torque = 20.0 + error * 1.0 
            load_res = 5.0 # Heavy Load applied
            phase_cmd = np.sin(2 * np.pi * config.BASE_FREQ * t)
        
        inputs = {'phase_advance': phase_cmd, 'drive_torque': drive_torque, 'load_resistance': load_res}
        derivs, p_elec, p_therm = calculate_derivatives(t, y, config, inputs)
        
        y[0] += derivs[0] * dt # theta
        y[1] += derivs[1] * dt # omega
        y[2] += derivs[2] * dt # temp
        y[3] += derivs[3] * dt # pressure
        
        # Safety Trips
        if y[3] > config.MAX_PRESSURE_VESSEL:
            sim_state.failed = True; sim_state.fail_reason = "VESSEL RUPTURE"
        if y[2] > config.MAX_TEMP_ELECTRODE:
            sim_state.failed = True; sim_state.fail_reason = "ELECTRODE MELTDOWN"
        
        sim_state.history['time'].append(t)
        sim_state.history['rpm'].append(rpm)
        sim_state.history['power_elec'].append(p_elec)
        sim_state.history['temp_core'].append(y[2])

    return sim_state

if __name__ == "__main__":
    results = run_simulation()
    if not results.failed:
        print(f"SUCCESS. Peak Power: {max(results.history['power_elec'])/1000:.1f} kW. Final RPM: {results.history['rpm'][-1]:.1f}")
        # Note: Plotting requires a GUI or saving to file. Termux user should assume textual output or save plot.
    else:
        print(f"FAILURE: {results.fail_reason}")
