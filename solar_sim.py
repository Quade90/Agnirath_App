import os
import numpy as np
import pandas as pd

# given parameters
NUM_CELLS = 66
GROUP_SIZE = 22
DIODE_DROP = 0.9
EFF = 0.241
VMP = 0.755
IMP = 5.51
MPPT_EFF = 0.985

# Thermal voltage approx
Vt = 0.026
n = 1.3

# Estimate Is from MPP
Is = IMP / (np.exp(VMP/(n*Vt)) - 1)

# load data
df = pd.read_csv("data/Shading data - Sheet1.csv")
df.columns = df.columns.str.strip()
df["Shaded cells"] = df["Shaded cells"].fillna("-")
df["Timestamp"] = pd.to_datetime(df["Timestamp"], format="%H:%M", errors='coerce')

# Function to parse shaded cells string
def parse_shaded_cells(s):
    if pd.isna(s) or s.strip() == "-":
        return []
    
    cells = []
    parts = s.split(",")
    
    for part in parts:
        part = part.strip()
        
        if "-" in part:
            a, b = map(int, part.split("-"))
            for i in range(a-1, b):
                if 0 <= i < NUM_CELLS:
                    cells.append(i)
        else:
            idx = int(part) - 1
            if 0 <= idx < NUM_CELLS:
                cells.append(idx)
    
    return cells

# Function to calculate cell voltage for a given current and photocurrent
def cell_voltage(I, Iph):
    return n*Vt * np.log((Iph - I)/Is + 1)

# Function to calculate group voltage
def group_voltage(I, group_cells):
    if I > np.min(group_cells):
        return -DIODE_DROP
    
    V_sum = 0
    for Iph in group_cells:
        V_sum += cell_voltage(I, Iph)
    
    return V_sum

# Function to calculate total string voltage
def string_voltage(I, cells_Iph):
    total_V = 0
    
    for g in range(0, NUM_CELLS, GROUP_SIZE):
        group = cells_Iph[g:g+GROUP_SIZE]
        total_V += group_voltage(I, group)
    
    return total_V

# MPPT algorithm (Perturb & Observe)
def mppt_step(V, I, P_prev, duty, direction, step=0.01):
    P = V * I
    
    if P > P_prev:
        duty += direction * step
    else:
        direction *= -1
        duty += direction * step
    
    duty = np.clip(duty, 0.01, 0.99)
    return duty, P, direction

# Run simulation
results = []

duty = 0.5
P_prev = 0
direction = 1

for _, row in df.iterrows():
    
    irradiance = row["Irradiance (W/m^2)"]
    shaded = parse_shaded_cells(row["Shaded cells"])
    
    if irradiance < 1:
        results.append({
            "time": row["Timestamp"],
            "irradiance": irradiance,
            "voltage": 0,
            "current": 0,
            "power": 0
        })
        continue
    
    Iph_base = IMP * (irradiance / 1000)
    
    cells_Iph = np.full(NUM_CELLS, Iph_base)
    
    for idx in shaded:
        cells_Iph[idx] *= 0.2
    
    for _ in range(50):
        I = duty * np.max(cells_Iph)
        V = string_voltage(I, cells_Iph)
        
        duty, P_prev, direction = mppt_step(V, I, P_prev, duty, direction)
    
    P_out = V * I * MPPT_EFF
    
    results.append({
        "time": row["Timestamp"],
        "irradiance": irradiance,
        "voltage": V,
        "current": I,
        "power": P_out
    })


results_df = pd.DataFrame(results)

# Clean formatting
results_df["time"] = results_df["time"].dt.strftime("%H:%M")
results_df = results_df.round(3)

print(results_df.head())

# Save results
os.makedirs("solar_sim", exist_ok=True)
results_df.to_csv("solar_sim/output.csv", index=False)