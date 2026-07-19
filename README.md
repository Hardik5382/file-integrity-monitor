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
- Returns an exit code for automation

## Project Structure

```text
file-integrity-monitor/
├── fim.py
├── README.md
├── .gitignore
└── test_files/
    ├── config.txt
    └── notes.txt

## Requirements
Python 3.10 or later
No third-party Python packages required


## Usage
Create a baseline

```
python3 fim.py create test_files

```
Create a baseline at a custom location:
```
python3 fim.py create test_files --output baseline.json

```
Check file integrity
```
python3 fim.py check test_files
```
Specify a baseline file:
```
python3 fim.py check test_files --baseline baseline.json
```
Generate a JSON report
```
python3 fim.py check test_files --report-directory reports
```
Example Detection

```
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

Exit Codes
```
0   No integrity changes detected
1   Integrity changes detected or an application error occurred
130 Operation cancelled by the user

```

How It Works
```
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
Security Notes

```

A file integrity monitor detects changes but does not determine whether every change is malicious.

The baseline must be created from a trusted system state. An attacker who can modify both the monitored files and the baseline may be able to hide changes.

For stronger protection, production deployments should:

store the baseline separately from the monitored directory
restrict baseline write permissions
digitally sign or authenticate baseline files
forward reports to a separate logging system
run checks using a dedicated low-privilege account
```
Educational Purpose
```

This project was created as part of a practical cybersecurity learning portfolio.
```

Save and exit.

## 3. Check the project files
```
bash
find . -maxdepth 3 -type f | sort
```
You should see approximately:

```
./.gitignore
./README.md
./fim.py
./test_files/config.txt
./test_files/notes.txt
```
Generated files such as baseline.json and files under reports/ may still exist locally, but Git will ignore them.

##  Author 
Hardik Patel
