"""What this computer can run: OS, CPU, memory, disk, graphics and Ollama.

scan() returns one plain dict (saved in the database, shown in the setup wizard and Settings). Every probe is
best-effort and time-limited: a value that can't be detected is None, never a guess. Works on macOS, Windows and Linux
with only the Python standard library.
"""
import ctypes
import json
import os
import platform
import re
import shutil
import subprocess
import sys
import urllib.request

GB = 1024 ** 3
IS_MAC = sys.platform == "darwin"
IS_WIN = sys.platform.startswith("win")


def _run(cmd, timeout=8):
    """Output of a command, or "" if it is missing, fails or takes too long. Never uses a shell."""
    try:
        kw = {"creationflags": 0x08000000} if IS_WIN else {}  # CREATE_NO_WINDOW: no console flashing up
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, **kw)
        return p.stdout if p.returncode == 0 else ""
    except (OSError, subprocess.SubprocessError, ValueError):
        return ""


def _gb(n):
    return round(n / GB, 1) if n else None


# ───────────────────────── OS + CPU ─────────────────────────

def os_info():
    info = {"system": platform.system(), "release": platform.release(), "version": platform.version(),
            "name": platform.system(), "arch": platform.machine().lower()}
    if IS_MAC:
        v = platform.mac_ver()[0]
        info["name"] = "macOS " + v if v else "macOS"
        # Python running under Rosetta reports x86_64 on an Apple Silicon Mac
        if _run(["sysctl", "-n", "sysctl.proc_translated"]).strip() == "1":
            info["arch"] = "arm64"
            info["rosetta"] = True
    elif IS_WIN:
        info["name"] = "Windows " + platform.release()
        try:
            build = int(platform.version().split(".")[-1])
            if build >= 22000 and platform.release() == "10":
                info["name"] = "Windows 11"
        except ValueError:
            pass
    else:
        try:
            with open("/etc/os-release") as f:
                m = re.search(r'^PRETTY_NAME="?([^"\n]+)', f.read(), re.M)
            if m:
                info["name"] = m.group(1)
        except OSError:
            pass
    info["arch"] = {"amd64": "x86_64", "aarch64": "arm64"}.get(info["arch"], info["arch"])
    return info


def cpu_info():
    name = ""
    if IS_MAC:
        name = _run(["sysctl", "-n", "machdep.cpu.brand_string"]).strip()
    elif IS_WIN:
        name = platform.processor()
    else:
        try:
            with open("/proc/cpuinfo") as f:
                m = re.search(r"^model name\s*:\s*(.+)$", f.read(), re.M)
            name = m.group(1).strip() if m else ""
        except OSError:
            pass
    return {"name": name or platform.processor() or None, "cores": os.cpu_count()}


# ───────────────────────── memory + disk ─────────────────────────

def memory_bytes():
    """Total and available RAM in bytes (None when unknown)."""
    total = avail = None
    if IS_MAC:
        t = _run(["sysctl", "-n", "hw.memsize"]).strip()
        total = int(t) if t.isdigit() else None
        vm = _run(["vm_stat"])
        page = re.search(r"page size of (\d+) bytes", vm)
        if page:
            size = int(page.group(1))
            pages = {k: int(v) for k, v in re.findall(r"Pages (free|inactive|speculative|purgeable):\s+(\d+)", vm)}
            avail = sum(pages.values()) * size if pages else None
    elif IS_WIN:
        class MEMORYSTATUSEX(ctypes.Structure):
            _fields_ = [("dwLength", ctypes.c_ulong), ("dwMemoryLoad", ctypes.c_ulong),
                        ("ullTotalPhys", ctypes.c_ulonglong), ("ullAvailPhys", ctypes.c_ulonglong),
                        ("ullTotalPageFile", ctypes.c_ulonglong), ("ullAvailPageFile", ctypes.c_ulonglong),
                        ("ullTotalVirtual", ctypes.c_ulonglong), ("ullAvailVirtual", ctypes.c_ulonglong),
                        ("ullAvailExtendedVirtual", ctypes.c_ulonglong)]
        st = MEMORYSTATUSEX()
        st.dwLength = ctypes.sizeof(MEMORYSTATUSEX)
        try:
            if ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(st)):
                total, avail = int(st.ullTotalPhys), int(st.ullAvailPhys)
        except (AttributeError, OSError):
            pass
    else:
        try:
            with open("/proc/meminfo") as f:
                m = dict(re.findall(r"^(\w+):\s+(\d+) kB", f.read(), re.M))
            total = int(m["MemTotal"]) * 1024 if "MemTotal" in m else None
            avail = int(m["MemAvailable"]) * 1024 if "MemAvailable" in m else None
        except OSError:
            pass
    return total, avail


def disk_free(path):
    p = path
    while p and not os.path.exists(p):
        p = os.path.dirname(p)
    try:
        u = shutil.disk_usage(p or os.path.expanduser("~"))
        return {"path": path, "total_gb": _gb(u.total), "free_gb": _gb(u.free)}
    except OSError:
        return {"path": path, "total_gb": None, "free_gb": None}


# ───────────────────────── graphics ─────────────────────────

def gpu_info(ram_total):
    """List of GPUs: name, vendor, vram_gb (None if unknown), unified (shares system memory)."""
    gpus = []
    if IS_MAC and (platform.machine() == "arm64" or _run(["sysctl", "-n", "hw.optional.arm64"]).strip() == "1"):
        # Apple chip: the graphics are part of the chip and share its memory. Asking system_profiler takes many
        # seconds on some Macs, so read the chip name instead.
        chip = _run(["sysctl", "-n", "machdep.cpu.brand_string"]).strip() or "Apple chip"
        return [{"name": chip, "vendor": "Apple", "vram_gb": _gb(ram_total), "unified": True, "cores": None}]
    if IS_MAC:
        raw = _run(["system_profiler", "SPDisplaysDataType", "-json"], timeout=8)
        try:
            for g in json.loads(raw).get("SPDisplaysDataType", []):
                name = g.get("sppci_model") or g.get("_name") or "GPU"
                vram = g.get("spdisplays_vram") or g.get("spdisplays_vram_shared") or ""
                m = re.search(r"(\d+)\s*(GB|MB)", vram)
                gb = (int(m.group(1)) / (1 if m.group(2) == "GB" else 1024)) if m else None
                apple = "apple" in name.lower() or g.get("sppci_vendor", "").lower().find("apple") >= 0
                gpus.append({"name": name, "vendor": "Apple" if apple else (g.get("sppci_vendor") or "").replace("sppci_vendor_", ""),
                             "vram_gb": _gb(ram_total) if apple else (round(gb, 1) if gb else None), "unified": apple,
                             "cores": g.get("sppci_cores")})
        except (ValueError, AttributeError):
            pass
    nv = _run(["nvidia-smi", "--query-gpu=name,memory.total", "--format=csv,noheader,nounits"])
    for line in nv.strip().splitlines():
        parts = [p.strip() for p in line.split(",")]
        if len(parts) == 2 and parts[1].replace(".", "").isdigit():
            gpus.append({"name": parts[0], "vendor": "NVIDIA", "vram_gb": round(float(parts[1]) / 1024, 1), "unified": False})
    if IS_WIN and not nv:
        # AdapterRAM is capped at 4 GB by Windows, so it is only a lower bound; NVIDIA cards are read above instead
        raw = _run(["powershell", "-NoProfile", "-Command",
                    "Get-CimInstance Win32_VideoController | Select-Object Name,AdapterRAM | ConvertTo-Json"], timeout=20)
        try:
            items = json.loads(raw) if raw.strip() else []
            for g in (items if isinstance(items, list) else [items]):
                name = g.get("Name") or "GPU"
                ram = g.get("AdapterRAM") or 0
                vendor = "AMD" if re.search(r"amd|radeon", name, re.I) else "Intel" if "intel" in name.lower() else ""
                gpus.append({"name": name, "vendor": vendor, "vram_gb": _gb(ram) if ram and ram < 4 * GB else None,
                             "vram_note": "4 GB or more (Windows doesn't report more)" if ram and ram >= 4 * GB - 1 else "",
                             "unified": vendor == "Intel"})
        except ValueError:
            pass
    if not IS_MAC and not IS_WIN and not nv:
        for line in _run(["lspci"]).splitlines():
            if re.search(r"VGA|3D|Display", line):
                name = line.split(":", 2)[-1].strip()
                vendor = "AMD" if re.search(r"AMD|ATI", name) else "Intel" if "Intel" in name else ""
                gpus.append({"name": name, "vendor": vendor, "vram_gb": None, "unified": vendor == "Intel"})
    return gpus


def acceleration(os_i, gpus):
    """How Ollama will run models here: metal (Apple Silicon), cuda (NVIDIA), rocm (AMD, Linux/Windows) or cpu."""
    if IS_MAC and os_i.get("arch") == "arm64":
        return "metal"
    if any(g["vendor"] == "NVIDIA" for g in gpus):
        return "cuda"
    if any(g["vendor"] == "AMD" and (g.get("vram_gb") or 0) >= 4 for g in gpus) and not IS_MAC:
        return "rocm"
    return "cpu"


# ───────────────────────── Ollama ─────────────────────────

def _ollama_binary():
    found = shutil.which("ollama")
    if found:
        return found
    candidates = []
    if IS_MAC:
        candidates = ["/usr/local/bin/ollama", "/opt/homebrew/bin/ollama", "/Applications/Ollama.app/Contents/Resources/ollama",
                      os.path.expanduser("~/Applications/Ollama.app/Contents/Resources/ollama")]
    elif IS_WIN:
        local = os.environ.get("LOCALAPPDATA", "")
        candidates = [os.path.join(local, "Programs", "Ollama", "ollama.exe")]
    else:
        candidates = ["/usr/local/bin/ollama", "/usr/bin/ollama"]
    return next((c for c in candidates if os.path.isfile(c)), None)


def models_dir():
    return os.environ.get("OLLAMA_MODELS") or os.path.join(os.path.expanduser("~"), ".ollama", "models")


def _get(url, timeout=3):
    with urllib.request.urlopen(url, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8"))


def ollama_info(base_url="http://127.0.0.1:11434"):
    base = base_url.rstrip("/")
    info = {"url": base, "installed": False, "binary": None, "running": False, "version": None, "models": [],
            "loaded": [], "models_dir": models_dir(), "error": ""}
    info["binary"] = _ollama_binary()
    info["installed"] = bool(info["binary"]) or (IS_MAC and (os.path.isdir("/Applications/Ollama.app")
                                                             or os.path.isdir(os.path.expanduser("~/Applications/Ollama.app"))))
    try:
        info["version"] = _get(base + "/api/version").get("version")
        info["running"] = True
        info["installed"] = True  # it answers, so it's there (e.g. installed somewhere we didn't look)
    except Exception as e:
        info["error"] = "Ollama isn't running" if info["installed"] else "Ollama isn't installed"
        if info["binary"]:
            m = re.search(r"(\d+\.\d+\.\d+)", _run([info["binary"], "--version"]))
            info["version"] = m.group(1) if m else None
        return info
    try:
        for m in _get(base + "/api/tags").get("models", []):
            d = m.get("details") or {}
            info["models"].append({"name": m.get("name"), "size_gb": _gb(m.get("size") or 0),
                                   "family": d.get("family"), "parameters": d.get("parameter_size"),
                                   "quantization": d.get("quantization_level"), "format": d.get("format")})
    except Exception as e:
        info["error"] = "Couldn't list models: %s" % e
    try:
        info["loaded"] = [{"name": m.get("name"), "vram_gb": _gb(m.get("size_vram") or 0)}
                          for m in _get(base + "/api/ps").get("models", [])]
    except Exception:
        pass
    return info


# ───────────────────────── everything ─────────────────────────

def scan(ollama_url="http://127.0.0.1:11434", data_dir=None):
    os_i = os_info()
    total, avail = memory_bytes()
    gpus = gpu_info(total)
    oll = ollama_info(ollama_url)
    return {
        "os": os_i,
        "cpu": cpu_info(),
        "memory": {"total_gb": _gb(total), "available_gb": _gb(avail)},
        "disk": {"models": disk_free(oll["models_dir"]), "app": disk_free(data_dir or os.getcwd())},
        "gpus": gpus,
        "acceleration": acceleration(os_i, gpus),
        "ollama": oll,
        "python": platform.python_version(),
    }


if __name__ == "__main__":
    print(json.dumps(scan(), indent=2))
