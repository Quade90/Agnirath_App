import numpy as np
import matplotlib.pyplot as plt

# given parameters
Vs = 100
C = 0.001

Rp = 250
Rd = 100

Rr = 1000
Cr = 0.002

V_drop = 8

tau_p = Rp * C
tau_d = Rd * C
tau_r = Rr * Cr

t_total = 3
t = np.linspace(0, t_total, 1000)

t_precharge_end = 0.75
t_shutdown = 1.0

V = np.zeros_like(t)
V_relay = np.zeros_like(t)

relay_on = True

# simulate voltages
for i, ti in enumerate(t):

    if ti < t_precharge_end:
        V[i] = Vs * (1 - np.exp(-ti / tau_p))

    elif ti < t_shutdown:
        V[i] = Vs

    else:
        if relay_on:
            V[i] = Vs * np.exp(-(ti - t_shutdown) / tau_d)
        else:
            V[i] = V[i-1]

    if ti < t_shutdown:
        V_relay[i] = 12

    else:
        V_relay[i] = 12 * np.exp(-(ti - t_shutdown) / tau_r)

    if V_relay[i] < V_drop:
        relay_on = False


# Switch states for plotting
S2 = np.zeros_like(t)
S3 = np.zeros_like(t)
S5 = np.zeros_like(t)

for i, ti in enumerate(t):
    if ti >= 0:
        S5[i] = 1

    if ti < t_precharge_end:
        S3[i] = 1

    if ti >= t_precharge_end and ti < t_shutdown:
        S2[i] = 1


# Plotting
plt.figure(figsize=(10,6))

plt.plot(t, V, label="DC Link Voltage")
plt.plot(t, V_relay, label="Relay Capacitor Voltage", linestyle=':')

plt.plot(t, S2 * Vs, '--', label="Switch 2")
plt.plot(t, S3 * Vs, '--', label="Switch 3")
plt.plot(t, S5 * Vs, '--', label="Switch 5")

plt.axhline(V_drop, linestyle=':', label="Relay Dropout Voltage")

plt.xlabel("Time (s)")
plt.ylabel("Voltage")
plt.title("Precharge + Relay Hold + Discharge")
plt.legend()
plt.grid()

plt.show()