
from hardware_tools import collect_hardware_info


class HardwareAssistant:

    def __init__(self):
        self.previous_topic = None

        # Only these predefined hardware tools can be selected.
        self.available_tools = {
            "cpu": "cpu",
            "memory": "memory",
            "storage": "storage",
            "gpu": "gpu"
        }

    def select_tool(self, question):
        """Select an allow-listed hardware inspection tool."""

        question = question.lower().strip()

        keywords = {
            "cpu": [
                "cpu", "processor", "cores", "threads",
                "computing power", "processing power"
            ],
            "memory": [
                "ram", "memory", "available memory",
                "system memory"
            ],
            "storage": [
                "storage", "ssd", "hdd", "disk",
                "drive", "nvme", "hard drive"
            ],
            "gpu": [
                "gpu", "graphics", "graphics card",
                "video card", "display adapter"
            ]
        }

        for topic, words in keywords.items():
            if any(word in question for word in words):
                self.previous_topic = topic
                return self.available_tools[topic]

        follow_up_phrases = [
            "what about",
            "and what about",
            "tell me more",
            "its details",
            "more details",
            "how much",
            "explain it",
            "what else"
        ]

        if (
            self.previous_topic
            and any(phrase in question for phrase in follow_up_phrases)
        ):
            return self.available_tools[self.previous_topic]

        return None

    def identify_topic(self, question):
        """Maintain compatibility with the existing tests."""

        return self.select_tool(question)

    def format_answer(self, topic, data):

        if not data:
            return "No hardware information was returned."

        if data.get("success") is False:
            return data.get("error", "Hardware information is unavailable.")

        # CPU
        if topic == "cpu":

            if "physical_cores" in data:
                frequency = data.get("frequency_mhz")

                answer = (
                    f"Processor: {data.get('processor')}\n"
                    f"Physical cores: {data.get('physical_cores')}\n"
                    f"Logical cores: {data.get('logical_cores')}"
                )

                if frequency is not None:
                    answer += f"\nCurrent frequency: {frequency:.0f} MHz"

                return answer

            if "processor" in data:
                return (
                    f"Processor: {data.get('processor')}\n"
                    f"Architecture: {data.get('architecture')}\n"
                    f"Logical cores: {data.get('logical_cores')}\n"
                    f"Cores per socket: {data.get('cores_per_socket')}\n"
                    f"Threads per core: {data.get('threads_per_core')}\n"
                    f"Maximum frequency: {data.get('max_frequency_mhz')} MHz"
                )

            return data.get("output", "CPU details unavailable.")

        # RAM
        if topic == "memory":

            if "total_gb" in data:
                return (
                    f"Total RAM: {data['total_gb']} GB\n"
                    f"Available RAM: {data['available_gb']} GB\n"
                    f"Used RAM: "
                    f"{round(data['used_bytes'] / (1024 ** 3), 2)} GB"
                )

            details = data.get("memory_details", {})

            if details.get("success"):
                return (
                    f"Total RAM: {details['total_gb']} GB\n"
                    f"Available RAM: {details['available_gb']} GB\n"
                    f"Free RAM: {details['free_gb']} GB"
                )

            return details.get("error", "RAM information unavailable.")

        # STORAGE
        if topic == "storage":

            if "volumes" in data:
                volumes = data["volumes"]

                if not volumes.get("success"):
                    return volumes.get(
                        "error", "Storage information unavailable."
                    )

                disks = volumes.get("disks", [])
                lines = ["Storage volumes:"]

                for disk in disks:
                    lines.append(
                        f"{disk['device']} - "
                        f"{disk['total_gb']} GB total, "
                        f"{disk['free_gb']} GB free"
                    )

                physical = data.get("physical_disks", {})

                if physical.get("success"):
                    lines.append("\nPhysical disk information:")

                    for disk in physical.get("data", []):
                        size = disk.get("Size")
                        size_gb = (
                            round(int(size) / (1024 ** 3), 2)
                            if size else "Unknown"
                        )

                        model = disk.get(
                            "FriendlyName",
                            disk.get("Model", "Unknown model")
                        )

                        bus = disk.get(
                            "BusType",
                            disk.get("InterfaceType", "Unknown")
                        )

                        lines.append(
                            f"Model: {model}\n"
                            f"Capacity: {size_gb} GB\n"
                            f"Bus type: {bus}"
                        )

                        if str(bus).lower() == "nvme":
                            lines.append("Your SSD uses NVMe.")
                        elif str(bus).lower() == "sata":
                            lines.append("Your SSD uses SATA.")

                return "\n".join(lines)

            if "devices" in data:
                devices = data["devices"]

                if not devices:
                    return "No storage devices were detected."

                lines = ["Storage devices:"]

                for device in devices:
                    lines.append(
                        f"Device: {device['name']}\n"
                        f"Model: {device['model']}\n"
                        f"Size: {device['size']}\n"
                        f"Type: {device['type']}\n"
                        f"Transport: {device['transport']}\n"
                        f"Mount point: {device['mountpoint']}\n"
                        f"Filesystem: {device['filesystem']}"
                    )

                return "\n\n".join(lines)

            return data.get("output", "Storage information unavailable.")

        # GPU
        if topic == "gpu":

            if "data" in data:
                devices = data["data"]

                if not devices:
                    return "No GPU information was reported by Windows."

                lines = ["Graphics hardware:"]

                for device in devices:
                    lines.append(
                        f"Name: {device.get('Name', 'Unknown')}\n"
                        f"Driver: {device.get('DriverVersion', 'Unknown')}"
                    )

                    memory = device.get("AdapterRAM")

                    if memory:
                        lines.append(
                            f"Reported graphics memory: "
                            f"{round(int(memory) / (1024 ** 3), 2)} GB"
                        )

                return "\n".join(lines)

            if "devices" in data:
                devices = data["devices"]

                if not devices:
                    return "No supported graphics controller was detected."

                return (
                    "Graphics hardware detected:\n"
                    + "\n".join(devices)
                )

            return data.get("output", "GPU information unavailable.")

        return "I couldn't format this hardware information."

    def answer_question(self, question):

        selected_tool = self.select_tool(question)

        if selected_tool is None:
            return (
                "I couldn't identify the hardware component. "
                "Please ask about CPU, RAM, storage, or GPU."
            )

        # Only the selected allow-listed category is inspected.
        data = collect_hardware_info(selected_tool)

        return self.format_answer(selected_tool, data)
