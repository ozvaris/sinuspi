
import numpy as np
import matplotlib.pyplot as plt

# --- Parameters for a clear ellipse ---
GM = 1.0          # gravitational parameter
a  = 1.0          # semi-major axis
e  = 0.6          # eccentricity (clear ellipse)
# Start at apoapsis (purely tangential velocity)
r = np.array([a*(1+e), 0.0], dtype=float)
v = np.array([0.0, np.sqrt(GM*(2/(a*(1+e)) - 1/a))], dtype=float)

# --- Integrator settings ---
dt = 0.001
T  = 2*np.pi*np.sqrt(a**3/GM)     # one Kepler period
steps = int(1.2*T/dt)             # simulate ~1.2 periods

def acc(r):
    rr = np.hypot(r[0], r[1])
    return -GM * r / (rr**3)

def energy(r, v):
    rr = np.hypot(r[0], r[1])
    return 0.5*np.dot(v,v) - GM/rr

xs, ys, Es = [], [], []
a_prev = acc(r)

for _ in range(steps):
    # velocity-Verlet (symplectic)
    v_half = v + 0.5*dt*a_prev
    r = r + dt*v_half
    a_new = acc(r)
    v = v_half + 0.5*dt*a_new
    a_prev = a_new

    xs.append(r[0])
    ys.append(r[1])
    Es.append(energy(r, v))

# --- Plots (each in its own figure) ---
plt.figure()
plt.plot(xs, ys, linewidth=1.0)
plt.gca().set_aspect('equal', 'box')
plt.title("Clear ellipse from Newton's 1/r^2 (a=1, e=0.6)")
plt.xlabel("x")
plt.ylabel("y")

plt.figure()
plt.plot(Es, linewidth=1.0)
plt.title("Specific energy E(t)")
plt.xlabel("step")
plt.ylabel("E")

plt.show()
