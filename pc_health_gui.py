import tkinter as tk
from tkinter import ttk
import psutil
import time
import threading

def update_stats():
    old_net = psutil.net_io_counters()
    old_sent, old_recv = old_net.bytes_sent, old_net.bytes_recv

    while True:
        # CPU & Memory
        cpu = psutil.cpu_percent(interval=1)
        mem = psutil.virtual_memory().percent
        disk = psutil.disk_usage("/").percent

        # Network (calculate speed)
        new_net = psutil.net_io_counters()
        new_sent, new_recv = new_net.bytes_sent, new_net.bytes_recv
        upload_speed = (new_sent - old_sent) / 1024  # KB/s
        download_speed = (new_recv - old_recv) / 1024  # KB/s
        old_sent, old_recv = new_sent, new_recv

        # Uptime
        uptime_seconds = time.time() - psutil.boot_time()
        uptime_hours = int(uptime_seconds // 3600)

        # Update GUI
        cpu_bar['value'] = cpu
        mem_bar['value'] = mem
        disk_bar['value'] = disk

        cpu_label.config(text=f"CPU Usage: {cpu}%")
        mem_label.config(text=f"Memory Usage: {mem}%")
        disk_label.config(text=f"Disk Usage: {disk}%")

        net_label.config(
            text=f"Upload: {upload_speed:.1f} KB/s | Download: {download_speed:.1f} KB/s"
        )
        uptime_label.config(text=f"Uptime: {uptime_hours} hrs")

        time.sleep(1)

# --- GUI Setup ---
root = tk.Tk()
root.title("PC Health Monitor")
root.geometry("420x350")
root.resizable(False, False)

# CPU
cpu_label = tk.Label(root, text="CPU Usage: 0%", font=("Segoe UI", 12))
cpu_label.pack(pady=5)
cpu_bar = ttk.Progressbar(root, length=350, mode="determinate")
cpu_bar.pack()

# Memory
mem_label = tk.Label(root, text="Memory Usage: 0%", font=("Segoe UI", 12))
mem_label.pack(pady=5)
mem_bar = ttk.Progressbar(root, length=350, mode="determinate")
mem_bar.pack()

# Disk
disk_label = tk.Label(root, text="Disk Usage: 0%", font=("Segoe UI", 12))
disk_label.pack(pady=5)
disk_bar = ttk.Progressbar(root, length=350, mode="determinate")
disk_bar.pack()

# Network
net_label = tk.Label(root, text="Upload: 0 KB/s | Download: 0 KB/s", font=("Segoe UI", 12))
net_label.pack(pady=10)

# Uptime
uptime_label = tk.Label(root, text="Uptime: 0 hrs", font=("Segoe UI", 12))
uptime_label.pack(pady=10)

# Run updates in background
threading.Thread(target=update_stats, daemon=True).start()

root.mainloop()
