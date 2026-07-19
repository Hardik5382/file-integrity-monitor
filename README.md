# Python File Integrity Monitor

A command-line file integrity monitoring tool written in Python.

The tool creates a trusted SHA-256 baseline for a directory and later compares the current files against that baseline.

## Features

- Recursively scans directories
- Calculates SHA-256 file hashes
- Creates JSON baselines
- Detects added files
- Detects modified files
- Detects deleted files
- Reports unchanged files
- Generates timestamped JSON reports
- Returns exit codes for automation

## Project Structure

```text
file-integrity-monitor/
├── fim.py
├── README.md
├── .gitignore
└── test_files/
    ├── config.txt
    └── notes.txt
```

## Requirements

- Python 3.10 or later
- No third-party Python packages required

## Usage

### Create a baseline

```bash
python3 fim.py create test_files
```

Create a baseline at a custom location:

```bash
python3 fim.py create test_files --output baseline.json
```

### Check file integrity

```bash
python3 fim.py check test_files
```

Specify a baseline file:

```bash
python3 fim.py check test_files --baseline baseline.json
```

### Generate a JSON report

```bash
python3 fim.py check test_files --report-directory reports
```

## Example Detection

```text
========== FILE INTEGRITY RESULTS ==========
[ADDED]     backdoor.txt
[MODIFIED]  config.txt
[DELETED]   notes.txt

========== SUMMARY ==========
Added:     1
Modified:  1
Deleted:   1
Unchanged: 0

[!] Integrity changes detected.
```

## Exit Codes

| Exit code | Meaning |
|---|---|
| `0` | No integrity changes detected |
| `1` | Integrity changes detected or an application error occurred |
| `130` | Operation cancelled by the user |

## How It Works

```text
Directory
   |
   v
Recursive file scan
   |
   v
SHA-256 hash calculation
   |
   v
Baseline JSON
   |
   v
Future scan and comparison
   |
   +--> Added
   +--> Modified
   +--> Deleted
   +--> Unchanged
```

## Security Notes

A file integrity monitor detects changes, but it does not determine whether every change is malicious.

The baseline must be created from a trusted system state. An attacker who can modify both the monitored files and the baseline may be able to hide changes.

For stronger protection, production deployments should:

- Store the baseline separately from the monitored directory
- Restrict baseline write permissions
- Digitally sign or authenticate baseline files
- Forward reports to a separate logging system
- Run checks using a dedicated low-privilege account

## Limitations

- The tool detects file-content changes but does not identify who made the change
- File metadata changes are not currently monitored
- The baseline is stored as unsigned JSON
- Real-time monitoring is not currently implemented

## Educational Purpose

This project was created as part of a practical cybersecurity learning portfolio.

## Author

Hardik Patel
