import numpy as np
import matplotlib.pyplot as plt
from scipy.integrate import solve_ivp

# given parameters
m = 250
Cr = 0.012
g = 9.81
rho = 1.15
A = 1.0
Cd = 0.118

v_max = 85 * (1000/3600)

# Choose powers below limit
powers = [500, 800, 1200, 1600]

t_span = (0, 200)
t_eval = np.linspace(*t_span, 1000)

plt.figure()

for Pm in powers:
    def dvdt(t, v):
        v = max(v[0], 0.1)
        
        term1 = Pm / v
        term2 = Cr * m * g
        term3 = 0.5 * rho * A * Cd * v**2
        
        return [(term1 - term2 - term3) / m]

    sol = solve_ivp(dvdt, t_span, [0.1], t_eval=t_eval)
    v = sol.y[0]

    plt.plot(sol.t, v * 3.6, label=f'P = {Pm:.0f} W')

plt.xlabel("Time (s)")
plt.ylabel("Velocity (km/h)")
plt.title("Velocity vs Time for Different Motor Powers")
plt.legend()
plt.grid()

plt.show()