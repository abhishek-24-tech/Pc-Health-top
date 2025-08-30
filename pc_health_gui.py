import tkinter as tk
from tkinter import ttk
import psutil
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import time

# Main Window
root = tk.Tk()
root.title("PC Health Monitor")
root.geometry("600x500")

# CPU Usage Bar
cpu_label = tk.Label(root, text="CPU Usage", font=("Segoe UI", 12))
cpu_label.pack()
cpu_bar = ttk.Progressbar(root, length=400, mode="determinate")
cpu_bar.pack(pady=5)

# Memory Usage Bar
mem_label = tk.Label(root, text="Memory Usage", font=("Segoe UI", 12))
mem_label.pack()
mem_bar = ttk.Progressbar(root, length=400, mode="determinate")
mem_bar.pack(pady=5)

# Labels to show %
cpu_percent_label = tk.Label(root, text="0%", font=("Segoe UI", 10))
cpu_percent_label.pack()

mem_percent_label = tk.Label(root, text="0%", font=("Segoe UI", 10))
mem_percent_label.pack()

# ----------------- Update Loop -----------------
def update_stats():
    # CPU
    cpu = psutil.cpu_percent(interval=0.5)
    cpu_bar["value"] = cpu
    cpu_percent_label.config(text=f"{cpu}%")

    # Memory
    mem = psutil.virtual_memory().percent
    mem_bar["value"] = mem
    mem_percent_label.config(text=f"{mem}%")

    root.after(1000, update_stats)  # refresh every 1 second

update_stats()

root.mainloop()
