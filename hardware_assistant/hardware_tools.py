import json
import platform
import shutil
import subprocess
import psutil
from pathlib import Path

# Fixed, read-only Linux commands.
ALLOWED_COMMANDS = {
    "cpu": ["lscpu"],
    "memory": ["free", "-b"],
    "storage": [
        "lsblk", "-J", "-o",
        "NAME,SIZE,TYPE,TRAN,MODEL,MOUNTPOINT,FSTYPE"
    ],
    "gpu": ["lspci"]
}


def run_read_only_command(tool_name):
    """Execute only predefined Linux hardware commands."""

    if tool_name not in ALLOWED_COMMANDS:
        return {"success": False, "error": "Tool is not allow-listed."}

    if platform.system() != "Linux":
        return {"success": False, "error": "This command requires Linux."}

    command = ALLOWED_COMMANDS[tool_name]

    if shutil.which(command[0]) is None:
        return {
            "success": False,
            "error": f"Required command '{command[0]}' is unavailable."
        }

    try:
        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=10,
            check=False,
            shell=False
        )

        if result.returncode != 0:
            return {
                "success": False,
                "error": result.stderr.strip() or "Command failed."
            }

        return {
            "success": True,
            "tool": tool_name,
            "output": result.stdout.strip()
        }

    except (subprocess.TimeoutExpired, OSError) as error:
        return {"success": False, "error": str(error)}



def parse_linux_cpu(output):
    """Convert lscpu text into structured CPU information."""

    cpu_info = {}

    for line in output.splitlines():
        if ":" not in line:
            continue

        key, value = line.split(":", 1)
        cpu_info[key.strip()] = value.strip()

    def get_integer(key):
        try:
            return int(cpu_info.get(key, "0"))
        except (ValueError, TypeError):
            return 0

    return {
        "success": True,
        "processor": cpu_info.get("Model name", "Unknown"),
        "architecture": cpu_info.get("Architecture", "Unknown"),
        "logical_cores": get_integer("CPU(s)"),
        "cores_per_socket": get_integer("Core(s) per socket"),
        "threads_per_core": get_integer("Thread(s) per core"),
        "max_frequency_mhz": cpu_info.get("CPU max MHz", "Unknown")
    }

def parse_linux_storage(output):
    """Parse lsblk JSON output into structured storage information."""

    try:
        data = json.loads(output)
        devices = []

        def process_device(device):
            devices.append({
                "name": device.get("name", "Unknown"),
                "size": device.get("size", "Unknown"),
                "type": device.get("type", "Unknown"),
                "transport": device.get("tran") or "Unknown",
                "model": device.get("model") or "Unknown",
                "mountpoint": device.get("mountpoint") or "Not mounted",
                "filesystem": device.get("fstype") or "Unknown"
            })

            for child in device.get("children", []):
                process_device(child)

        for device in data.get("blockdevices", []):
            process_device(device)

        return {
            "success": True,
            "devices": devices
        }

    except (json.JSONDecodeError, TypeError, AttributeError):
        return {
            "success": False,
            "error": "Could not parse Linux storage information."
        }

def read_memory_details():
    """Read and normalize memory information from Linux /proc/meminfo."""

    meminfo_path = Path("/proc/meminfo")

    if not meminfo_path.exists():
        return {
            "success": False,
            "error": "Memory information unavailable."
        }

    try:
        memory = {}

        for line in meminfo_path.read_text().splitlines():
            key, value = line.split(":", 1)
            memory[key.strip()] = int(value.strip().split()[0])

        total_kb = memory.get("MemTotal", 0)
        available_kb = memory.get("MemAvailable", 0)
        free_kb = memory.get("MemFree", 0)

        return {
            "success": True,
            "total_gb": round(total_kb / (1024 ** 2), 2),
            "available_gb": round(available_kb / (1024 ** 2), 2),
            "free_gb": round(free_kb / (1024 ** 2), 2)
        }

    except (OSError, ValueError, IndexError):
        return {
            "success": False,
            "error": "Could not parse memory information."
        }

def windows_cpu():
    return {
        "success": True,
        "processor": platform.processor() or "Not reported",
        "physical_cores": psutil.cpu_count(logical=False),
        "logical_cores": psutil.cpu_count(logical=True),
        "frequency_mhz": (
            psutil.cpu_freq().current if psutil.cpu_freq() else None
        )
    }


def windows_memory():
    memory = psutil.virtual_memory()

    return {
        "success": True,
        "total_bytes": memory.total,
        "available_bytes": memory.available,
        "used_bytes": memory.used,
        "total_gb": round(memory.total / (1024 ** 3), 2),
        "available_gb": round(memory.available / (1024 ** 3), 2)
    }


def windows_storage():
    disks = []

    for partition in psutil.disk_partitions(all=False):
        try:
            usage = psutil.disk_usage(partition.mountpoint)

            disks.append({
                "device": partition.device,
                "mountpoint": partition.mountpoint,
                "filesystem": partition.fstype,
                "total_gb": round(usage.total / (1024 ** 3), 2),
                "used_gb": round(usage.used / (1024 ** 3), 2),
                "free_gb": round(usage.free / (1024 ** 3), 2)
            })

        except (PermissionError, OSError):
            continue

    return {
        "success": True,
        "disks": disks,
        "note": "These are mounted volumes, not necessarily physical disks."
    }


WINDOWS_POWERSHELL_QUERIES = {
    "gpu": (
        "Get-CimInstance Win32_VideoController | "
        "Select-Object Name,AdapterRAM,DriverVersion | "
        "ConvertTo-Json"
    ),
    "physical_disks": """
        $disks = Get-PhysicalDisk -ErrorAction SilentlyContinue |
            Select-Object FriendlyName, MediaType, BusType, Size

        if (-not $disks) {
            $disks = Get-CimInstance Win32_DiskDrive |
                Select-Object Model, MediaType, InterfaceType, Size
        }

        $disks | ConvertTo-Json
    """
}


WINDOWS_POWERSHELL_QUERIES = {
    "gpu": (
        "Get-CimInstance Win32_VideoController | "
        "Select-Object Name,AdapterRAM,DriverVersion | "
        "ConvertTo-Json"
    ),
    "physical_disks": """
        $disks = Get-PhysicalDisk -ErrorAction SilentlyContinue |
            Select-Object FriendlyName, MediaType, BusType, Size

        if (-not $disks) {
            $disks = Get-CimInstance Win32_DiskDrive |
                Select-Object Model, MediaType, InterfaceType, Size
        }

        $disks | ConvertTo-Json
    """
}


def windows_powershell_query(query_name):
    """Run only predefined PowerShell hardware queries."""

    if query_name not in WINDOWS_POWERSHELL_QUERIES:
        return {
            "success": False,
            "error": "PowerShell query is not allow-listed."
        }

    script = WINDOWS_POWERSHELL_QUERIES[query_name]

    try:
        result = subprocess.run(
            [
                "powershell.exe",
                "-NoProfile",
                "-NonInteractive",
                "-Command",
                script
            ],
            capture_output=True,
            text=True,
            timeout=15,
            check=False,
            shell=False
        )

        if result.returncode != 0:
            return {
                "success": False,
                "error": result.stderr.strip() or "PowerShell query failed."
            }

        output = result.stdout.strip()

        if not output:
            return {"success": True, "data": []}

        data = json.loads(output)

        if isinstance(data, dict):
            data = [data]

        return {"success": True, "data": data}

    except (subprocess.TimeoutExpired, OSError, json.JSONDecodeError) as error:
        return {"success": False, "error": str(error)}

def windows_gpu():
    return windows_powershell_query("gpu")

def windows_physical_disks():
    """Read physical disk details, including the reported bus type."""
    return windows_powershell_query("physical_disks")

def collect_hardware_info(topic):
    """Collect hardware information for Windows or Linux."""

    system = platform.system()

    if topic not in ALLOWED_COMMANDS:
        return {"success": False, "error": "Unsupported hardware category."}

    if system == "Windows":
        if topic == "cpu":
            return windows_cpu()

        if topic == "memory":
            return windows_memory()

        if topic == "storage":
            return {
                "success": True,
                "volumes": windows_storage(),
                "physical_disks": windows_physical_disks()
            }

        if topic == "gpu":
            return windows_gpu()


    elif system == "Linux":
        if topic == "gpu":
            result = run_read_only_command("gpu")

            if not result.get("success"):
                return result

            return parse_linux_gpu(result["output"])

        if topic == "memory":
            return {
                "command_data": run_read_only_command("memory"),
                "memory_details": read_memory_details()
            }

        
        if topic == "storage":
            result = run_read_only_command("storage")

            if not result.get("success"):
                return result

            return parse_linux_storage(result["output"])

        return run_read_only_command(topic)

    return {
        "success": False,
        "error": f"Operating system '{system}' is not supported."
    }

def parse_linux_gpu(output):
    devices = []

    for line in output.splitlines():
        lower_line = line.lower()

        if any(controller in lower_line for controller in [
            "vga compatible controller",
            "3d controller",
            "display controller"
        ]):
            devices.append(line.split(": ", 1)[-1].strip())

    return {
        "success": True,
        "devices": devices
    }
