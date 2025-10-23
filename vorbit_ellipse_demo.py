
import numpy as np
import matplotlib.pyplot as plt

GM = 1.0
r = np.array([1.0, 0.0], dtype=float)
v = np.array([0.0, 0.40], dtype=float)
dt = 0.005
steps = 120000

def acc(r):
    rr = np.hypot(r[0], r[1])
    return -GM * r / (rr**3)

def energy(r, v):
    rr = np.hypot(r[0], r[1])
    return 0.5*np.dot(v,v) - GM/rr

xs, ys, Es = [], [], []
a = acc(r)
for _ in range(steps):
    v_half = v + 0.5*dt*a
    r = r + dt*v_half
    a_new = acc(r)
    v = v_half + 0.5*dt*a_new
    a = a_new
    xs.append(r[0]); ys.append(r[1]); Es.append(energy(r, v))

plt.figure(); plt.plot(xs, ys); plt.gca().set_aspect('equal','box')
plt.title("Orbit from Newton's 1/r^2 law (Velocity-Verlet)")
plt.xlabel("x"); plt.ylabel("y")
plt.figure(); plt.plot(Es); plt.title("Specific energy E(t)"); plt.xlabel("step"); plt.ylabel("E")
plt.show()
