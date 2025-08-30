import tkinter as tk
from tkinter import ttk
import psutil
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import time
import threading

# Create the main window
root = tk.Tk()
root.title("PC Health Monitor")
root.geometry("800x600")

# Create a matplotlib figure
fig, ax = plt.subplots(figsize=(6, 4))
ax.set_title("CPU & Memory Usage Over Time")
ax.set_xlabel("Time (s)")
ax.set_ylabel("Usage %")

# Data lists
time_data = []
cpu_data = []
mem_data = []

# Plot lines
cpu_line, = ax.plot([], [], label="CPU %", color="red")
mem_line, = ax.plot([], [], label="Memory %", color="blue")
ax.legend()

# Embed matplotlib figure in Tkinter
canvas = FigureCanvasTkAgg(fig, master=root)
canvas.get_tk_widget().pack(pady=20)

# Update function
start_time = time.time()

def update_graph():
    while True:
        current_time = round(time.time() - start_time, 1)
        cpu_percent = psutil.cpu_percent()
        mem_percent = psutil.virtual_memory().percent

        # Append new values
        time_data.append(current_time)
        cpu_data.append(cpu_percent)
        mem_data.append(mem_percent)

        # Keep only last 50 points
        time_data[:] = time_data[-50:]
        cpu_data[:] = cpu_data[-50:]
        mem_data[:] = mem_data[-50:]

        # Update line data
        cpu_line.set_data(time_data, cpu_data)
        mem_line.set_data(time_data, mem_data)

        ax.relim()
        ax.autoscale_view()

        canvas.draw()
        time.sleep(1)

# Run update in background thread
threading.Thread(target=update_graph, daemon=True).start()

# Run Tkinter loop
root.mainloop()
