import pandas as pd
import os

# given parameters
eta = 0.237
A_panel = 6
dt = 600

rho = 1.15
Cd = 0.118
A_frontal = 1
Crr = 0.012
m = 330
g = 9.81

motor_eff = 0.98
drivetrain_eff = 0.99

E_init = 3.1
E_max = 3.1

# load data
df_original = pd.read_csv("data/solar_data.csv")
df_original['period_end'] = pd.to_datetime(df_original['period_end'])

df_original = df_original[
    (df_original['period_end'].dt.day >= 24) &
    (df_original['period_end'].dt.day <= 28)
].reset_index(drop=True)


# simulation function
def run_sim(speed_kmh, label):

    df = df_original.copy()

    v = speed_kmh / 3.6

    F_drag = 0.5 * rho * Cd * A_frontal * v**2
    F_roll = Crr * m * g
    F_total = F_drag + F_roll

    P_mech = F_total * v
    P_battery = P_mech / (motor_eff * drivetrain_eff)
    E_drive_step = P_battery * dt / 3.6e6

    distance_per_step = speed_kmh * (dt / 3600)

    E_battery = E_init

    distance_today = 0
    total_distance = 0

    battery_history = []
    distance_today_list = []
    total_distance_list = []

    prev_day = df['period_end'].iloc[0].date()

    for i in range(len(df)):

        row = df.iloc[i]
        time = row['period_end']
        current_day = time.date()
        GHI = row['GHI']

        E_solar = GHI * A_panel * eta * dt / 3.6e6

        hour = time.hour
        driving = 8 <= hour < 17

        if current_day != prev_day:
            distance_today = 0

        if driving and total_distance < 3022 and E_battery > 0:
            E_battery += (E_solar - E_drive_step)

            distance_today += distance_per_step
            total_distance += distance_per_step

            if total_distance > 3022:
                total_distance = 3022

        else:
            E_battery += E_solar

        E_battery = max(0, min(E_battery, E_max))

        battery_history.append(E_battery)
        distance_today_list.append(distance_today)
        total_distance_list.append(total_distance)

        prev_day = current_day

    df[f'battery_{label}'] = battery_history
    df[f'distance_today_{label}'] = distance_today_list
    df[f'total_distance_{label}'] = total_distance_list

    # Save results
    os.makedirs("energy_consumption", exist_ok=True)
    df.to_csv(f"energy_consumption/{label}.csv", index=False)

    print(f"\n--- {label} ---")
    print(f"Speed: {speed_kmh} km/h")
    print(f"Final distance: {total_distance:.1f} km")
    print(f"Final battery: {E_battery:.2f} kWh")


# Run simulations
x = 67.16

run_sim(x, "base")
run_sim(x + 10, "plus10")
run_sim(x + 20, "plus20")