import numpy as np
import matplotlib.pyplot as plt
from scipy.optimize import fsolve

# given parameters
rho = 1.15
A = 1
Cd = 0.118
Cr = 0.012
m = 330
g = 9.81

# Power range (W)
def equation(v, Pm):
    return 0.5 * rho * A * Cd * v**3 + (Cr * m * g) * v - Pm

Pm_values = np.linspace(100, 2000, 50)

v_max = []

for Pm in Pm_values:
    v_guess = 10
    v_solution = fsolve(equation, v_guess, args=(Pm))[0]
    v_max.append(v_solution)

# Plotting
plt.plot(Pm_values, v_max)

plt.xlabel("Power (W)")
plt.ylabel("Max Velocity (m/s)")
plt.title("Max Velocity vs Power")
plt.grid()

plt.show()