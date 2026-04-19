import os
import pandas as pd

# base parameters
cell_eff = 0.241
mppt_eff = 0.985

motor_eff = 0.98
drivetrain_eff = 0.99

A_panel = 6
dt = 600

rho = 1.15
Cd_base = 0.118
A_frontal_base = 1
Crr = 0.012
m_base = 330
g = 9.81

E_init = 3.1
E_max = 3.1

speed_kmh = 67.16

# load data
df_original = pd.read_csv("data/solar_data.csv")
df_original['period_end'] = pd.to_datetime(df_original['period_end'])

df_original = df_original[
    (df_original['period_end'].dt.day >= 24) &
    (df_original['period_end'].dt.day <= 28)
].reset_index(drop=True)

combined_df = df_original.copy()

# simulation function
def run_sim(label, cell_eff, mppt_eff, Cd, m, A_frontal, store_distance=False):

    df = df_original.copy()

    eta = cell_eff * mppt_eff
    v = speed_kmh / 3.6

    F_drag = 0.5 * rho * Cd * A_frontal * v**2
    F_roll = Crr * m * g
    F_total = F_drag + F_roll

    P_mech = F_total * v
    P_battery = P_mech / (motor_eff * drivetrain_eff)

    E_drive_step = P_battery * dt / 3.6e6
    distance_per_step = speed_kmh * (dt / 3600)

    E_battery = E_init
    total_distance = 0

    battery_history = []
    distance_list = []

    battery_at_finish = None
    finished = False

    for i in range(len(df)):

        row = df.iloc[i]
        time = row['period_end']
        GHI = row['GHI']

        E_solar = GHI * A_panel * eta * dt / 3.6e6

        hour = time.hour
        driving = 8 <= hour < 17

        if driving and total_distance < 3022 and E_battery > 0:
            E_battery += (E_solar - E_drive_step)
            total_distance += distance_per_step

            if total_distance >= 3022 and not finished:
                battery_at_finish = E_battery
                finished = True
                total_distance = 3022
        else:
            E_battery += E_solar

        E_battery = max(0, min(E_battery, E_max))

        battery_history.append(E_battery)
        distance_list.append(total_distance)

    df[f"battery_{label}"] = battery_history
    if store_distance:
        df["distance_km"] = distance_list

    os.makedirs("upgrades", exist_ok=True)
    df.to_csv(f"upgrades/{label}_upgrade.csv", index=False)

    print(f"\n--- {label.upper()} ---")
    if finished:
        print(f"Battery at finish: {battery_at_finish:.2f} kWh")
    else:
        print(f"Did NOT finish. Distance reached: {total_distance:.1f} km")

    return battery_at_finish, finished, total_distance, battery_history, distance_list


# baseline run
base_finish, base_done, base_dist, bh, dist = run_sim(
    "base",
    cell_eff,
    mppt_eff,
    Cd_base,
    m_base,
    A_frontal_base,
    store_distance=True
)

combined_df["battery_base"] = bh
combined_df["distance_km"] = dist

print("\nBASELINE COMPLETE")

# store results for comparison
results = {}

def run_and_store(label, ce, me, cd, m, A):
    finish_bat, done, dist, bh, _ = run_sim(label, ce, me, cd, m, A)
    combined_df[f"battery_{label}"] = bh
    results[label] = (finish_bat, done, dist)


# run individual upgrades
run_and_store("panel_eff", cell_eff * 1.02, mppt_eff, Cd_base, m_base, A_frontal_base)
run_and_store("drag", cell_eff, mppt_eff, Cd_base - 0.03, m_base, A_frontal_base)
run_and_store("mass", cell_eff, mppt_eff, Cd_base, m_base - 30, A_frontal_base)
run_and_store("frontal_area", cell_eff, mppt_eff, Cd_base, m_base, A_frontal_base - 0.1)
run_and_store("mppt", cell_eff, mppt_eff * 1.01, Cd_base, m_base, A_frontal_base)

# run combined upgrade
run_and_store(
    "combined",
    cell_eff * 1.02,
    mppt_eff * 1.01,
    Cd_base - 0.03,
    m_base - 30,
    A_frontal_base - 0.1
)

# comparison of results
print("\n--- COMPARISON ---")

best_upgrade = None
best_dist = -1
best_battery = -1

for key, (bat, done, dist) in results.items():

    if key == "combined":
        continue

    print(f"\n{key.upper()}:")

    if done:
        print(f"→ Finished, battery at finish: {bat:.2f} kWh")
    else:
        print(f"→ Did NOT finish, distance: {dist:.1f} km")

    # 🔥 Core logic
    if dist > best_dist:
        best_dist = dist
        best_battery = bat if done else -1
        best_upgrade = key

    elif dist == best_dist:
        # tie → compare battery ONLY if both finished
        if done and best_battery != -1 and bat > best_battery:
            best_battery = bat
            best_upgrade = key

# computing best upgrade
print("\n--- BEST UPGRADE ---")

if best_upgrade:
    print(f"Best performing: {best_upgrade.upper()}")
    print(f"Distance achieved: {best_dist:.1f} km")

    if best_battery != -1:
        print(f"Battery at finish: {best_battery:.2f} kWh")
    else:
        print("Did not finish the race (furthest distance achieved)")
else:
    print("No upgrade found")

combined_df.to_csv("upgrades/all_results.csv", index=False)
print("\nSaved combined results to upgrades/all_results.csv")