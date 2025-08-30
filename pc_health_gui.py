import tkinter as tk
import psutil
import matplotlib
matplotlib.use("TkAgg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import numpy as np

def create_speedometer(ax, value, label, max_value=100):
    ax.clear()
    ax.set_xlim(-1.2, 1.2)
    ax.set_ylim(-1.2, 1.2)
    ax.axis("off")

    # Background arc with color zones (TOP arc)
    theta = np.linspace(-np.pi/2, np.pi/2, 100)
    ax.plot(np.cos(theta), np.sin(theta), color="green", linewidth=10)
    theta = np.linspace(0, np.pi/2, 50)
    ax.plot(np.cos(theta), np.sin(theta), color="yellow", linewidth=10)
    theta = np.linspace(np.pi/3, np.pi/2, 20)
    ax.plot(np.cos(theta), np.sin(theta), color="red", linewidth=10)

    # Needle (map value 0→-90°, max→90°)
    angle = -np.pi/2 + (value / max_value) * np.pi
    x = np.cos(angle)
    y = np.sin(angle)
    ax.arrow(0, 0, x, y, width=0.03, head_width=0.15, head_length=0.15, fc='red', ec='red')

    # Ticks (0 to max_value)
    for v in range(0, max_value+1, 20):
        ang = -np.pi/2 + (v / max_value) * np.pi
        tx, ty = 1.1*np.cos(ang), 1.1*np.sin(ang)
        ax.text(tx, ty, str(v), ha="center", va="center", fontsize=8, weight="bold")

    # Value in center
    ax.text(0, -0.3, f"{value:.1f}%", ha="center", fontsize=12, fontweight="bold")
    ax.text(0, -0.6, label, ha="center", fontsize=10)

root = tk.Tk()
root.title("PC Health Monitor")

fig, (ax_cpu, ax_mem) = plt.subplots(1, 2, figsize=(8, 4))
canvas = FigureCanvasTkAgg(fig, master=root)
canvas.get_tk_widget().pack()

def update_gauges():
    cpu = psutil.cpu_percent()
    mem = psutil.virtual_memory().percent

    create_speedometer(ax_cpu, cpu, "CPU")
    create_speedometer(ax_mem, mem, "Memory")

    canvas.draw()
    root.after(1000, update_gauges)

update_gauges()
root.mainloop()
