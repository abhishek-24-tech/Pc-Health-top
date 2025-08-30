"""
sys_health.py — terminal system health bar monitor (prototype)

Features:
- CPU usage (overall) as progress bar
- Memory usage as progress bar (used / total)
- Top N processes by CPU (or choose by memory) and a "runtime" bar that
  shows how long the process has been running relative to others

Dependencies:
  pip install psutil rich

Run:
  python sys_health.py
"""

import time
import psutil
from datetime import datetime
from rich.live import Live
from rich.table import Table
from rich.panel import Panel
from rich.progress import Progress, BarColumn, TextColumn, TimeElapsedColumn
from rich.layout import Layout
from rich.align import Align
from rich.console import Group, Console

console = Console()

REFRESH_SECONDS = 1.0
TOP_N = 6             # number of processes to show


def human_bytes(n: int) -> str:
    # simple human-readable bytes
    for unit in ["B", "KB", "MB", "GB", "TB"]:
        if abs(n) < 1024.0:
            return f"{n:3.1f}{unit}"
        n /= 1024.0
    return f"{n:.1f}PB"


def get_system_panels() -> Panel:
    """Return a Panel with CPU and Memory bars."""
    cpu_percent = psutil.cpu_percent(interval=None)
    vm = psutil.virtual_memory()
    mem_percent = vm.percent
    total_mem = human_bytes(vm.total)
    used_mem = human_bytes(vm.used)

    # build a small progress display using Progress (but not started)
    prog = Progress(
        TextColumn("[bold]CPU:[/bold]"),
        BarColumn(bar_width=None),
        TextColumn("{task.percentage:5.1f}%"),
        expand=True,
        transient=True,
    )
    mem_prog = Progress(
        TextColumn("[bold]MEM:[/bold]"),
        BarColumn(bar_width=None),
        TextColumn("{task.percentage:5.1f}%  "),
        TextColumn(f"{used_mem} / {total_mem}"),
        expand=True,
        transient=True,
    )

    # We just use task renderables — Progress requires tasks though — create ephemeral tasks
    cpu_task_id = prog.add_task("cpu", total=100, completed=cpu_percent)
    mem_task_id = mem_prog.add_task("mem", total=100, completed=mem_percent)

    group = Group(
        Align.center(prog.get_renderable(), vertical="middle"),
        Align.center(mem_prog.get_renderable(), vertical="middle"),
    )
    title = f" CPU {cpu_percent:.1f}%  •  MEM {mem_percent:.1f}% "
    return Panel(group, title=title, border_style="green")


def get_process_table() -> Table:
    """
    Returns a Table of top processes with columns:
    PID | Name | CPU% | Memory% | Uptime | Runtime bar
    Runtime bar shows runtime relative to the longest runtime among displayed processes.
    """
    procs = []
    now = time.time()
    for p in psutil.process_iter(["pid", "name", "cpu_percent", "memory_percent", "create_time"]):
        try:
            info = p.info
            # refresh CPU percent if 0 (psutil returns 0 initially); we will rely on cached values
            procs.append(info)
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue

    # choose top N by CPU percent (descending)
    procs_sorted = sorted(procs, key=lambda x: (x.get("cpu_percent") or 0), reverse=True)[:TOP_N]
    if not procs_sorted:
        tbl = Table()
        tbl.add_column("Info")
        tbl.add_row("No accessible processes")
        return tbl

    # compute runtimes and max runtime
    runtimes = []
    for p in procs_sorted:
        ct = p.get("create_time") or now
        runtime = max(0.0, now - ct)
        runtimes.append(runtime)
    max_runtime = max(runtimes) if runtimes else 1.0

    tbl = Table(expand=True)
    tbl.add_column("PID", width=6, justify="right")
    tbl.add_column("Name", overflow="fold")
    tbl.add_column("CPU%", justify="right", width=6)
    tbl.add_column("MEM%", justify="right", width=6)
    tbl.add_column("Uptime", justify="right", width=12)
    tbl.add_column("Runtime (rel)", justify="left")

    for idx, p in enumerate(procs_sorted):
        pid = str(p.get("pid", ""))
        name = str(p.get("name") or "")[:30]
        cpu = f"{p.get('cpu_percent') or 0:.1f}"
        mem = f"{p.get('memory_percent') or 0:.1f}"
        runtime = runtimes[idx]
        # uptime human
        hrs = int(runtime // 3600)
        mins = int((runtime % 3600) // 60)
        secs = int(runtime % 60)
        uptime_str = f"{hrs}h{mins:02d}m"
        # runtime bar: length proportional to runtime/max_runtime
        bar_width = 24
        filled = int((runtime / max_runtime) * bar_width) if max_runtime > 0 else 0
        bar = "[" + ("#" * filled).ljust(bar_width) + "]"
        tbl.add_row(pid, name, cpu, mem, uptime_str, bar)

    return tbl


def build_layout() -> Panel:
    """Assemble dashboard layout (top: system panels; bottom: process table)."""
    top_panel = get_system_panels()
    proc_table = get_process_table()
    layout_group = Group(top_panel, Panel(proc_table, title=f"Top {TOP_N} Processes (by CPU)"))
    return Panel(layout_group, title="[bold]Sys Health Monitor[/bold]")


def main_loop():
    # Warmup (psutil CPU sampling)
    psutil.cpu_percent(interval=None)
    with Live(console=console, refresh_per_second=4) as live:
        try:
            while True:
                panel = build_layout()
                live.update(panel)
                time.sleep(REFRESH_SECONDS)
        except KeyboardInterrupt:
            console.print("\nExiting...")

if __name__ == "__main__":
    main_loop()
