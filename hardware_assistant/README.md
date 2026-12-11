# Hardware Q&A Assistant for Linux Laptop

## 1. Project Overview

The Hardware Q&A Assistant is a command-line application that answers natural-language questions about a computer's hardware.

It collects actual system information using operating-system inspection tools instead of guessing hardware specifications.

The application supports questions about:
- CPU and processor details
- RAM and memory usage
- Storage devices and SSD information
- GPU and graphics hardware

Linux is the primary target platform. Windows support is also provided for development and demonstration.

## 2. Key Features

- Natural-language hardware question handling.
- CPU, RAM, storage and GPU information collection.
- Rule-based tool selection using keywords and synonyms.
- Follow-up question support using conversation context.
- Structured parsing of hardware command outputs.
- Read-only hardware inspection.
- Allow-listed system commands.
- Error handling for unavailable commands and unsupported topics.
- Automated unit tests using pytest.

## 3. Architecture

The application follows a tool-based architecture.

### Main Workflow

1. User enters a natural-language question.
2. The assistant identifies the relevant hardware category.
3. The appropriate hardware inspection function is selected.
4. The system collects hardware information.
5. Raw information is parsed into structured data.
6. The assistant generates a plain-language response.

### Main Components

- `main.py` – Command-line interface.
- `assistant.py` – Question classification, tool selection, follow-up handling and answer generation.
- `hardware_tools.py` – Hardware collection, command execution and output parsing.
- `tests/` – Automated test cases.

## 4. Hardware Inspection Tools

### Linux

The application uses predefined read-only commands and system files.

| Hardware | Inspection source |
|---|---|
| CPU | `lscpu` |
| RAM | `/proc/meminfo`, `free` |
| Storage | `lsblk` |
| GPU | `lspci` |

Additional hardware information is collected through Linux system files when available.

### Windows

For development and demonstration, the application also supports Windows through:

- `psutil` for CPU, memory and mounted-volume information.
- Predefined PowerShell queries for GPU and physical disk details.

## 5. Safety and Reliability

Safety is an important part of the implementation.

- Linux commands are selected from a predefined allow-list.
- PowerShell queries are selected from a fixed query registry.
- Arbitrary shell commands are rejected.
- Subprocess execution uses `shell=False`.
- Command execution has timeout limits.
- The application handles missing tools and permission errors.
- Hardware answers are based on collected system information rather than invented values.

The application is designed for read-only hardware inspection and does not intentionally modify hardware configuration or system files.

## 6. Installation and Execution

### Prerequisites

- Python 3.10 or later.
- Linux for the primary target environment.
- Windows for the supported development and demonstration environment.

### Install dependencies

```bash
pip install -r requirements.txt
```

### Run the application

```bash
python main.py
```

The application starts an interactive command-line session. Enter a hardware question to receive an answer. Use `exit` or `quit` to close the application.

## 7. Example Questions

```text
Tell me about my CPU.
How much RAM do I have?
Is my SSD NVMe?
What GPU do I have?
What about its details?
```

The assistant supports follow-up questions by remembering the previously selected hardware category.

## 8. Testing

The project uses pytest for automated testing.

Run the tests:

```bash
python -m pytest tests/test_hardware.py -v
```

The test suite covers:

- Hardware question classification.
- Synonym-based tool selection.
- Follow-up question handling.
- CPU, memory, storage and GPU parsing.
- Answer formatting.
- Rejection of arbitrary Linux commands.
- Rejection of arbitrary PowerShell queries.

Latest recorded test result: **19 tests passed.**

The command-line application was also manually tested on a Windows development machine.

Linux command execution has not yet been verified on a Linux laptop and should be tested in the target environment before claiming full Linux runtime verification.

## 9. Current Implementation and Limitations

The current version uses deterministic, rule-based question classification to select hardware inspection tools.

It does not currently integrate an LLM for dynamic tool calling or natural-language reasoning