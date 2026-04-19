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

# Multiple cruise velocities (all < 85 km/h)
v_cruise_list = [12, 16, 20, 23]

t_span = (0, 200)
t_eval = np.linspace(*t_span, 1000)

Pm_base = 1200  # W

plt.figure()
plt.figure()

for v_cruise in v_cruise_list:

    def dvdt(t, v):
        v = v[0]
        if v < 0.1:
            v = 0.1

        F_res = Cr*m*g + 0.5*rho*A*Cd*v**2

        if v < v_cruise:
            Pm = Pm_base
        else:
            Pm = F_res * v

        F_motor = Pm / v
        return [(F_motor - F_res) / m]

    sol = solve_ivp(dvdt, t_span, [0.1], t_eval=t_eval)
    t = sol.t
    v = sol.y[0]

    a = np.array([dvdt(0, [vi])[0] for vi in v])

    a_plot = np.clip(a, None, 0.5)  # cap at 0.5 m/s²
    a_plot[a_plot > 0.5] = np.nan

    # plotting
    plt.figure(1)
    plt.plot(t, v * 3.6, label=f'{v_cruise*3.6:.0f} km/h')

    plt.figure(2)
    plt.plot(t, a_plot, label=f'{v_cruise*3.6:.0f} km/h')

plt.figure(1)
plt.xlabel("Time (s)")
plt.ylabel("Velocity (km/h)")
plt.title("Velocity vs Time (Cruise Mode)")
plt.legend()
plt.grid()

plt.figure(2)
plt.xlabel("Time (s)")
plt.ylabel("Acceleration (m/s²)")
plt.title("Acceleration vs Time (Cruise Mode, capped)")
plt.legend()
plt.grid()

plt.show()