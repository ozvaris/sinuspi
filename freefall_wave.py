import numpy as np
import matplotlib.pyplot as plt
import matplotlib.animation as animation

# Grid setup
nx, ny = 100, 100
u = np.zeros((nx, ny))       # current wave state
u_prev = np.zeros((nx, ny))  # previous state
u_next = np.zeros((nx, ny))  # next state
c = 1.0
dt = 0.1
dx = dy = 1.0
c1 = (c * dt / dx)**2

# Falling mass
g = 9.81
mass = 1.0
h0 = 20.0   # initial height
top_y = h0
top_v = 0.0
impact = False
impact_frame = None

# Plot setup
fig, ax = plt.subplots()
im = ax.imshow(u, cmap='coolwarm', vmin=-0.1, vmax=0.1)
ball_plot, = ax.plot([], [], 'ko', markersize=8)

def update(frame):
    global u, u_prev, u_next, top_y, top_v, impact, impact_frame

    # Update falling top
    if not impact:
        top_v += g * dt
        top_y -= top_v * dt

        if top_y <= 0:
            impact = True
            impact_frame = frame
            top_y = 0

            # Apply impulse to wave (center hit)
            cx, cy = nx // 2, ny // 2
            impulse = 0.2 * mass * top_v  # impact magnitude
            u[cx-1:cx+2, cy-1:cy+2] += impulse  # blunt force ripple

    # Wave propagation
    if impact:
        u_next[1:-1, 1:-1] = (2 * u[1:-1, 1:-1] - u_prev[1:-1, 1:-1] +
                              c1 * (u[2:, 1:-1] + u[:-2, 1:-1] +
                                    u[1:-1, 2:] + u[1:-1, :-2] - 4 * u[1:-1, 1:-1]))

        # swap buffers
        u_prev, u, u_next = u, u_next, u_prev

    # Update plot
    im.set_array(u)

    # Draw ball (falling or on ground)
    cx, cy = nx // 2, ny // 2
    ball_plot.set_data([cy], [cx - top_y / dx]) # invert y for screen
    ball_plot.set_markersize(12)  # topu daha büyük yap
    # if impact and frame == impact_frame:
    #     ball_plot.set_color('red')  # change color on impact
    # else:
    #     ball_plot.set_color('black')  # reset color

    return [im, ball_plot]

ani = animation.FuncAnimation(fig, update, frames=300, interval=30, blit=True)
plt.show()
