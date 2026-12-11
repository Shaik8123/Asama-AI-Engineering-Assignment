import json
from hardware_tools import parse_linux_storage
from assistant import HardwareAssistant
from hardware_tools import run_read_only_command
from unittest.mock import mock_open, patch
from hardware_tools import read_memory_details
from hardware_tools import parse_linux_cpu, parse_linux_gpu
from assistant import HardwareAssistant

def test_cpu_question():
    assistant = HardwareAssistant()
    assert assistant.identify_topic("Tell me about my CPU") == "cpu"


def test_ram_question():
    assistant = HardwareAssistant()
    assert assistant.identify_topic("How much RAM do I have?") == "memory"


def test_storage_question():
    assistant = HardwareAssistant()
    assert assistant.identify_topic("Is my SSD NVMe?") == "storage"


def test_gpu_question():
    assistant = HardwareAssistant()
    assert assistant.identify_topic("What GPU do I have?") == "gpu"


def test_follow_up_question():
    assistant = HardwareAssistant()
    assistant.identify_topic("Tell me about my CPU")
    assert assistant.identify_topic("What about its details?") == "cpu"


def test_unknown_question():
    assistant = HardwareAssistant()
    assert assistant.identify_topic("What is the weather?") is None


def test_arbitrary_command_rejected():
    result = run_read_only_command("delete_files")
    assert result["success"] is False
    assert result["error"] == "Tool is not allow-listed."


def test_ram_answer_formatting():
    assistant = HardwareAssistant()

    result = assistant.format_answer(
        "memory",
        {
            "success": True,
            "total_gb": 16.0,
            "available_gb": 5.0,
            "used_bytes": 11 * (1024 ** 3)
        }
    )

    assert "Total RAM: 16.0 GB" in result
    assert "Available RAM: 5.0 GB" in result

def test_storage_answer_formatting():
    assistant = HardwareAssistant()

    result = assistant.format_answer(
        "storage",
        {
            "success": True,
            "volumes": {
                "success": True,
                "disks": [
                    {
                        "device": "C:\\",
                        "total_gb": 474.72,
                        "free_gb": 218.77
                    }
                ]
            },
            "physical_disks": {
                "success": True,
                "data": [
                    {
                        "FriendlyName": "Samsung SSD",
                        "BusType": "NVMe",
                        "Size": 512110190592
                    }
                ]
            }
        }
    )

    assert "Samsung SSD" in result
    assert "NVMe" in result
    assert "Your SSD uses NVMe." in result

def test_linux_memory_parsing():
    sample = (
        "MemTotal:       16384000 kB\n"
        "MemAvailable:    8192000 kB\n"
        "MemFree:         4096000 kB\n"
    )

    with patch("hardware_tools.Path.read_text", return_value=sample):
        with patch("hardware_tools.Path.exists", return_value=True):
            result = read_memory_details()

    assert result["success"] is True
    assert result["total_gb"] == 15.62
    assert result["available_gb"] == 7.81
    assert result["free_gb"] == 3.91

def test_linux_storage_parsing():
    sample = json.dumps({
        "blockdevices": [{
            "name": "nvme0n1",
            "size": "512G",
            "type": "disk",
            "tran": "nvme",
            "model": "Samsung SSD",
            "mountpoint": None,
            "fstype": None,
            "children": [{
                "name": "nvme0n1p1",
                "size": "512G",
                "type": "part",
                "tran": "nvme",
                "model": None,
                "mountpoint": "/",
                "fstype": "ext4"
            }]
        }]
    })

    result = parse_linux_storage(sample)

    assert result["success"] is True
    assert len(result["devices"]) == 2
    assert result["devices"][0]["name"] == "nvme0n1"
    assert result["devices"][0]["transport"] == "nvme"
    assert result["devices"][1]["mountpoint"] == "/"
    assert result["devices"][1]["filesystem"] == "ext4"
def test_linux_cpu_parsing():
    sample = """
Architecture:                    x86_64
CPU(s):                           8
Thread(s) per core:               2
Core(s) per socket:               4
Model name:                       Intel Core i5
CPU max MHz:                      4200.0000
"""

    result = parse_linux_cpu(sample)

    assert result["success"] is True
    assert result["architecture"] == "x86_64"
    assert result["logical_cores"] == 8
    assert result["cores_per_socket"] == 4
    assert result["threads_per_core"] == 2


def test_linux_gpu_parsing():
    sample = """
00:02.0 VGA compatible controller: Intel Corporation UHD Graphics
01:00.0 3D controller: NVIDIA Corporation Example GPU
"""

    result = parse_linux_gpu(sample)

    assert result["success"] is True
    assert len(result["devices"]) == 2
    assert "Intel Corporation UHD Graphics" in result["devices"][0]

def test_cpu_synonym_selection():
    assistant = HardwareAssistant()
    assert assistant.select_tool("How many cores does my processor have?") == "cpu"


def test_memory_synonym_selection():
    assistant = HardwareAssistant()
    assert assistant.select_tool("How much system memory is available?") == "memory"


def test_storage_synonym_selection():
    assistant = HardwareAssistant()
    assert assistant.select_tool("Is my laptop using NVMe?") == "storage"


def test_gpu_synonym_selection():
    assistant = HardwareAssistant()
    assert assistant.select_tool("Tell me about my display adapter") == "gpu"


def test_follow_up_keeps_previous_topic():
    assistant = HardwareAssistant()
    assistant.select_tool("What GPU do I have?")
    assert assistant.select_tool("What about its details?") == "gpu"

def test_arbitrary_powershell_query_rejected():
    from hardware_tools import windows_powershell_query

    result = windows_powershell_query(
        "Remove-Item important_file.txt"
    )

    assert result["success"] is False
    assert "not allow-listed" in result["error"]