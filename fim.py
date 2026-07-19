#!/usr/bin/env python3

import argparse
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path


HASH_ALGORITHM = "sha256"
CHUNK_SIZE = 65536


def calculate_sha256(file_path: Path) -> str:
    sha256 = hashlib.sha256()

    with file_path.open("rb") as file:
        while chunk := file.read(CHUNK_SIZE):
            sha256.update(chunk)

    return sha256.hexdigest()


def scan_directory(directory: Path) -> dict:
    results = {}

    for file_path in sorted(directory.rglob("*")):
        if not file_path.is_file():
            continue

        if file_path.is_symlink():
            print(f"[!] Skipping symbolic link: {file_path}")
            continue

        try:
            relative_path = file_path.relative_to(directory).as_posix()

            results[relative_path] = {
                "sha256": calculate_sha256(file_path),
                "size_bytes": file_path.stat().st_size,
            }

        except PermissionError:
            print(
                f"[!] Permission denied: {file_path}",
                file=sys.stderr,
            )

        except OSError as error:
            print(
                f"[!] Could not process {file_path}: {error}",
                file=sys.stderr,
            )

    return results


def create_baseline(directory: Path, output_file: Path) -> None:
    directory = directory.resolve()
    output_file = output_file.resolve()

    validate_directory(directory)

    print(f"[*] Scanning directory: {directory}")

    files = scan_directory(directory)

    baseline = {
        "metadata": {
            "created_at_utc": datetime.now(timezone.utc).isoformat(),
            "hash_algorithm": HASH_ALGORITHM,
            "monitored_directory": str(directory),
            "file_count": len(files),
        },
        "files": files,
    }

    output_file.parent.mkdir(parents=True, exist_ok=True)

    with output_file.open("w", encoding="utf-8") as file:
        json.dump(baseline, file, indent=4)

    print(f"[+] Baseline created: {output_file}")
    print(f"[+] Files recorded: {len(files)}")


def load_baseline(baseline_file: Path) -> dict:
    baseline_file = baseline_file.resolve()

    if not baseline_file.exists():
        raise FileNotFoundError(
            f"Baseline file does not exist: {baseline_file}"
        )

    if not baseline_file.is_file():
        raise ValueError(
            f"Baseline path is not a file: {baseline_file}"
        )

    try:
        with baseline_file.open("r", encoding="utf-8") as file:
            baseline = json.load(file)

    except json.JSONDecodeError as error:
        raise ValueError(
            f"Baseline contains invalid JSON: {error}"
        ) from error

    if "metadata" not in baseline or "files" not in baseline:
        raise ValueError(
            "Baseline is missing required metadata or file records."
        )

    if not isinstance(baseline["files"], dict):
        raise ValueError(
            "Baseline file records must be stored as a JSON object."
        )

    return baseline


def compare_files(baseline_files: dict, current_files: dict) -> dict:
    baseline_paths = set(baseline_files)
    current_paths = set(current_files)

    added = sorted(current_paths - baseline_paths)
    deleted = sorted(baseline_paths - current_paths)

    modified = []
    unchanged = []

    common_paths = sorted(baseline_paths & current_paths)

    for path in common_paths:
        baseline_hash = baseline_files[path].get("sha256")
        current_hash = current_files[path].get("sha256")

        if baseline_hash != current_hash:
            modified.append(path)
        else:
            unchanged.append(path)

    return {
        "added": added,
        "modified": modified,
        "deleted": deleted,
        "unchanged": unchanged,
    }


def print_results(results: dict) -> None:
    print()
    print("========== FILE INTEGRITY RESULTS ==========")

    for path in results["added"]:
        print(f"[ADDED]     {path}")

    for path in results["modified"]:
        print(f"[MODIFIED]  {path}")

    for path in results["deleted"]:
        print(f"[DELETED]   {path}")

    for path in results["unchanged"]:
        print(f"[UNCHANGED] {path}")

    print()
    print("========== SUMMARY ==========")
    print(f"Added:     {len(results['added'])}")
    print(f"Modified:  {len(results['modified'])}")
    print(f"Deleted:   {len(results['deleted'])}")
    print(f"Unchanged: {len(results['unchanged'])}")

def save_report(
    directory: Path,
    baseline_file: Path,
    results: dict,
    report_directory: Path,
) -> Path:
    report_directory = report_directory.resolve()
    report_directory.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now(timezone.utc)
    filename_timestamp = timestamp.strftime("%Y%m%dT%H%M%SZ")

    report_file = report_directory / (
        f"integrity_report_{filename_timestamp}.json"
    )

    report = {
        "metadata": {
            "generated_at_utc": timestamp.isoformat(),
            "monitored_directory": str(directory.resolve()),
            "baseline_file": str(baseline_file.resolve()),
            "hash_algorithm": HASH_ALGORITHM,
        },
        "summary": {
            "added": len(results["added"]),
            "modified": len(results["modified"]),
            "deleted": len(results["deleted"]),
            "unchanged": len(results["unchanged"]),
        },
        "changes": {
            "added": results["added"],
            "modified": results["modified"],
            "deleted": results["deleted"],
            "unchanged": results["unchanged"],
        },
    }

    with report_file.open("w", encoding="utf-8") as file:
        json.dump(report, file, indent=4)

    return report_file

def check_integrity(
    directory: Path,
    baseline_file: Path,
    report_directory: Path | None = None,
) -> int:
    directory = directory.resolve()

    validate_directory(directory)

    baseline = load_baseline(baseline_file)
    baseline_files = baseline["files"]

    print(f"[*] Loading baseline: {baseline_file.resolve()}")
    print(f"[*] Scanning directory: {directory}")

    current_files = scan_directory(directory)
    results = compare_files(baseline_files, current_files)

    print_results(results)

    if report_directory is not None:
        report_file = save_report(
            directory,
            baseline_file,
            results,
            report_directory,
        )

        print()
        print(f"[+] Report saved: {report_file}")

    changes_detected = (
        len(results["added"])
        + len(results["modified"])
        + len(results["deleted"])
    )

    if changes_detected > 0:
        print()
        print("[!] Integrity changes detected.")
        return 1

    print()
    print("[+] No integrity changes detected.")
    return 0

def validate_directory(directory: Path) -> None:
    if not directory.exists():
        raise FileNotFoundError(
            f"Directory does not exist: {directory}"
        )

    if not directory.is_dir():
        raise NotADirectoryError(
            f"Path is not a directory: {directory}"
        )


def parse_arguments() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Create and verify SHA-256 file-integrity baselines."
    )

    subparsers = parser.add_subparsers(
        dest="command",
        required=True,
    )

    create_parser = subparsers.add_parser(
        "create",
        help="Create a new integrity baseline",
    )

    create_parser.add_argument(
        "directory",
        type=Path,
        help="Directory to scan",
    )

    create_parser.add_argument(
        "-o",
        "--output",
        type=Path,
        default=Path("baseline.json"),
        help="Baseline output file",
    )

    check_parser = subparsers.add_parser(
        "check",
        help="Compare a directory against a baseline",
    )

    check_parser.add_argument(
        "directory",
        type=Path,
        help="Directory to scan",
    )

    check_parser.add_argument(
        "-b",
        "--baseline",
        type=Path,
        default=Path("baseline.json"),
        help="Baseline JSON file",
    )

    check_parser.add_argument(
        "-r",
        "--report-directory",
        type=Path,
        help="Directory where timestamped JSON reports are saved",
    )

    return parser.parse_args()

def main() -> None:
    arguments = parse_arguments()

    try:
        if arguments.command == "create":
            create_baseline(
                arguments.directory,
                arguments.output,
            )
            sys.exit(0)

        if arguments.command == "check":
            exit_code = check_integrity(
                arguments.directory,
                arguments.baseline,
                arguments.report_directory,
            )
            sys.exit(exit_code)
    except (
        FileNotFoundError,
        NotADirectoryError,
        PermissionError,
        ValueError,
    ) as error:
        print(f"[!] Error: {error}", file=sys.stderr)
        sys.exit(1)

    except KeyboardInterrupt:
        print(
            "\n[!] Operation cancelled by user.",
            file=sys.stderr,
        )
        sys.exit(130)


if __name__ == "__main__":
    main()

