import numpy as np
import matplotlib.pyplot as plt

# Physical constants
q = 1.602e-19
k = 1.381e-23
T = 300

# Solar cell parameters
I_ph = 5.0
I_s = 1e-10
n = 1.3

# Thermal voltage
Vt = (k*T)/q

# Voltage range
Voc_est = n * Vt * np.log(I_ph / I_s + 1)
V = np.linspace(0, Voc_est * 1.1, 500)

# I-V equation
I = I_ph - I_s * (np.exp(V / (n * Vt)) - 1)

Isc = I[0]
Voc = V[np.argmin(np.abs(I))]

# Plotting
plt.figure()

plt.plot(V, I, color='red', label='I-V Curve')

plt.scatter([0, Voc], [Isc, 0], color='black', zorder=5)

plt.text(0, Isc, "  Isc", fontsize=10)
plt.text(Voc, 0, "  Voc", fontsize=10)

plt.xlabel("Voltage (V)")
plt.ylabel("Current (A)")
plt.title("I-V Characteristics of a Solar Cell")
plt.grid()
plt.legend()

plt.show()