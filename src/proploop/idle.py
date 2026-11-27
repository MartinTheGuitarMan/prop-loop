"""Read-only 'is SkyLink using this machine?' check (BRIEF section 0, proposals/00 section B).

Only reads: launchctl list, ps, sysctl, memory_pressure, a heartbeat file. Installs nothing.
Every system call goes through a `Probe` so tests run offline with canned output.
"""
from __future__ import annotations

import datetime as dt
import os
import re
import subprocess
from dataclasses import dataclass, field
from pathlib import Path

LAUNCHD_PREFIXES = ("se.skylink.",)
# Command-line fragments that mean SkyLink or its rescue is working on the machine.
PROCESS_PATTERNS = ("skylink-station", "skylink", "colima", "limactl", "_lima/", "influxd", "com.apple.Virtualization.VirtualMachine")
CPU_PROCESS_PCT = 20.0      # a matching process above this counts as busy ...
RESCUE_PATTERNS = ("_lima/", "datadisk", "colima")  # ... except these count at any CPU level (VM/disk work)
LOAD_FRACTION = 0.5         # load1 above this fraction of cores = busy
SWAP_USED_MB = 2048
MIN_FREE_MEM_PCT = 20
WINDOW = (dt.time(8, 0), dt.time(16, 0))
HEARTBEAT = Path("~/RUNNING_SKYLINK")


class Probe:
    """Thin wrapper over the machine. Override in tests."""

    def run(self, *cmd: str) -> str:
        try:
            return subprocess.run(cmd, capture_output=True, text=True, timeout=15).stdout
        except (OSError, subprocess.SubprocessError):
            return ""

    def launchctl(self) -> str: return self.run("launchctl", "list")
    def ps(self) -> str: return self.run("ps", "-axo", "pid,pcpu,command")
    def swap(self) -> str: return self.run("sysctl", "-n", "vm.swapusage")
    def mem_pressure(self) -> str: return self.run("memory_pressure", "-Q")
    def loadavg(self) -> tuple[float, int]: return os.getloadavg()[0], os.cpu_count() or 1
    def exists(self, p: Path) -> bool: return p.expanduser().exists()
    def now(self) -> dt.datetime: return dt.datetime.now()
    def own_pid(self) -> int: return os.getpid()


@dataclass
class IdleResult:
    busy: bool
    reasons: list[str] = field(default_factory=list)


def in_window(now: dt.datetime, window: tuple[dt.time, dt.time] = WINDOW) -> bool:
    return window[0] <= now.time() < window[1]


def launchd_busy(text: str) -> list[str]:
    out = []
    for line in text.splitlines():
        parts = line.split(None, 2)
        if len(parts) == 3 and parts[0].isdigit() and parts[2].startswith(LAUNCHD_PREFIXES):
            out.append(f"launchd job running: {parts[2]} (pid {parts[0]})")
    return out


def process_busy(text: str, own_pid: int) -> list[str]:
    out = []
    for line in text.splitlines():
        m = re.match(r"\s*(\d+)\s+([\d.]+)\s+(.*)", line)
        if not m:
            continue
        pid, cpu, cmd = int(m.group(1)), float(m.group(2)), m.group(3)
        if pid == own_pid or "proploop" in cmd or "prop-loop" in cmd or cmd.startswith(("ps ", "grep ")):
            continue
        low = cmd.lower()
        if not any(p.lower() in low for p in PROCESS_PATTERNS):
            continue
        if cpu >= CPU_PROCESS_PCT or any(p in low for p in RESCUE_PATTERNS) and cpu >= 1.0:
            out.append(f"SkyLink-related process at {cpu:.0f}% CPU: {cmd[:80]}")
    return out


def swap_used_mb(text: str) -> float | None:
    m = re.search(r"used = ([\d.]+)([MG])", text)
    if not m:
        return None
    return float(m.group(1)) * (1024 if m.group(2) == "G" else 1)


def free_mem_pct(text: str) -> int | None:
    m = re.search(r"free percentage:\s*(\d+)%", text)
    return int(m.group(1)) if m else None


def check(probe: Probe | None = None) -> IdleResult:
    p = probe or Probe()
    reasons: list[str] = []
    if p.exists(HEARTBEAT):
        reasons.append(f"heartbeat file present: {HEARTBEAT}")
    reasons += launchd_busy(p.launchctl())
    reasons += process_busy(p.ps(), p.own_pid())
    load1, cores = p.loadavg()
    if load1 > cores * LOAD_FRACTION:
        reasons.append(f"load {load1:.1f} above {LOAD_FRACTION:.0%} of {cores} cores")
    sw = swap_used_mb(p.swap())
    if sw is not None and sw > SWAP_USED_MB:
        reasons.append(f"swap in use: {sw:.0f} MB")
    fm = free_mem_pct(p.mem_pressure())
    if fm is not None and fm < MIN_FREE_MEM_PCT:
        reasons.append(f"free memory {fm}% (< {MIN_FREE_MEM_PCT}%)")
    return IdleResult(bool(reasons), reasons)
