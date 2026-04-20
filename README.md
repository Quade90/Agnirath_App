# Agnirath Application — Jason Paul Manuel

This repository contains the supporting code and simulations for my Electrical Vertical application to [Agnirath](https://www.agnirath.in/), IIT Madras's solar car team.

The accompanying PDF (`Agnirath_Application_Jason.pdf`) covers five technical areas:

1. **Foundation** — Vehicle dynamics: rolling resistance, drag, power-velocity relationships, cruise control, and constant acceleration modelling.
2. **Solar** — Solar cell physics (diode equation, I-V characteristics), panel manufacturing, series/parallel configurations, shading effects, bypass diodes, and MPPT algorithms.
3. **Battery** — Li-ion cell chemistries, SOC/C-rate, series-parallel pack design, safe-state circuitry, precharge sequences, BMS architecture, and cell balancing.
4. **Drivetrain** — DC vs AC motors, PMSM/axial-flux analysis, MOSFETs, H-bridges, six-step commutation, bootstrapping, and regenerative braking.
5. **Energy Audit** — Full race simulation (3022 km over 5 days) modelling solar harvest, battery state, and the impact of various vehicle upgrades.
6. **Driver Interface** — Five hardware/software fault scenarios (switch debouncing, interrupt latency, brownout resets, display glare, inductive load transients) with fixes, plus a FreeRTOS-based fire detection system built on ESP32 in Wokwi using an MQ-2 gas sensor and DHT22.
7. **Telemetry** - Telemetry section covering the physical layer (modulation, frequency bands, antennas, dipole vs monopole, passive vs active) and the digital layer (LoRa vs WiFi comparison, ESP32 pinout, baud rate, digital vs analog signals).

---

## Scripts

### `vt_plot.py`
Simulates velocity vs. time for a vehicle under constant motor power using `solve_ivp`. Plots curves for four power levels (500 W – 1600 W) to illustrate how terminal velocity scales with power.

### `pv_plot.py`
Solves the force-balance equation numerically (`fsolve`) to find the maximum achievable velocity for a sweep of motor power values. Outputs a Power vs. Max Velocity curve.

### `cruise_control.py`
Models cruise control behaviour: the motor runs at full power (`Pm_base = 1200 W`) until the target cruise speed is reached, then throttles back to hold it. Plots velocity and acceleration vs. time for four cruise speeds.

### `IV_characteristics.py`
Plots the I-V curve of a single solar cell using the standard diode/photocurrent equation. Marks short-circuit current (Isc) and open-circuit voltage (Voc).

### `solar_sim.py`
Full solar array simulation across a day. Models 66 cells in 3 groups with bypass diodes, applies shading from a CSV input, and runs a Perturb & Observe MPPT algorithm. Outputs per-timestep voltage, current, and power to `solar_sim/output.csv`.

**Requires:** `data/Shading data - Sheet1.csv`

### `discharge.py`
Simulates the precharge → hold → discharge sequence of a DC link capacitor. Models the relay hold capacitor separately and checks when it drops below the relay dropout voltage. Plots DC link voltage, relay capacitor voltage, and switch states.

### `energy_consumption.py`
Race energy simulation at the calculated cruising speed (67.16 km/h) and ±10/20 km/h variants. Integrates solar harvest against drive power consumption for each 10-minute timestep over the race days. Saves per-scenario results to `energy_consumption/`.

**Requires:** `data/solar_data.csv`

### `upgrades.py`
Runs the same energy simulation across six configurations: baseline, and individual upgrades to panel efficiency (+2%), drag coefficient (−0.03), vehicle mass (−30 kg), frontal area (−0.1 m²), MPPT efficiency (+1%), plus a combined run of all upgrades. Reports distance reached and battery state at finish for each. Results saved to `upgrades/`.

**Requires:** `data/solar_data.csv`

---

## Dependencies

```
numpy
scipy
matplotlib
pandas
```

Install with:

```bash
pip install numpy scipy matplotlib pandas
```

Python 3.8+ recommended.

---

## Data Files (not included)

| File | Used by |
|---|---|
| `data/solar_data.csv` | `energy_consumption.py`, `upgrades.py` |
| `data/Shading data - Sheet1.csv` | `solar_sim.py` |

`solar_data.csv` should contain at minimum `period_end` (datetime) and `GHI` (W/m²) columns. `Shading data - Sheet1.csv` should contain `Timestamp`, `Irradiance (W/m^2)`, and `Shaded cells` columns.

---

## Output Directories

Scripts create these automatically:

- `solar_sim/` — MPPT simulation output
- `energy_consumption/` — Per-speed energy results
- `upgrades/` — Per-upgrade and combined results
