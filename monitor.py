"""On-demand SHA-256 file integrity checker (Python 3.9+)."""

import hashlib
import json
import os
from datetime import datetime, timezone
from pathlib import Path

PROJECT = Path(__file__).resolve().parent
DEFAULT_FOLDER = PROJECT / "test_folder"
BASELINE = PROJECT / "baseline.json"
REPORT = PROJECT / "report.txt"


def timestamp():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def hash_file(path):
    # Pseudocode: open the file as bytes, read in chunks, update SHA-256.
    digest = hashlib.sha256()
    with path.open("rb") as file:
        for chunk in iter(lambda: file.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def scan_folder(folder):
    # Pseudocode: walk the selected folder, hash regular files, save relative paths.
    # Stop on access errors rather than incorrectly reporting missing files.
    folder = Path(folder).resolve(strict=True)
    if not folder.is_dir():
        raise ValueError("Select a directory, not a file.")
    hashes = {}

    def raise_walk_error(error):
        raise error

    for root, directories, files in os.walk(folder, onerror=raise_walk_error):
        root = Path(root)
        # Do not follow symbolic links outside the selected folder.
        directories[:] = sorted(d for d in directories if not (root / d).is_symlink())
        for name in sorted(files):
            path = root / name
            if path.is_symlink() or not path.is_file():
                continue
            relative_name = path.relative_to(folder).as_posix()
            hashes[relative_name] = hash_file(path)
    return hashes


def validate_locations(folder, baseline, report):
    # Keep the program's output outside the monitored folder.
    folder = Path(folder).resolve(strict=True)
    if not folder.is_dir():
        raise ValueError("The selected path must be a directory.")
    for output in (baseline, report):
        output = Path(output).resolve()
        if output == folder or folder in output.parents:
            raise ValueError("Baseline and report must be outside the monitored folder.")
    return folder


def create_baseline(folder, baseline=BASELINE, report=REPORT):
    # Pseudocode: scan the folder, save original hashes, refuse accidental replacement.
    folder = validate_locations(folder, baseline, report)
    if Path(baseline).exists():
        raise FileExistsError("Baseline already exists. Preserve it; do not overwrite it accidentally.")
    hashes = scan_folder(folder)
    record = {"algorithm": "SHA-256", "folder": str(folder),
              "created_utc": timestamp(), "files": hashes}
    with Path(baseline).open("x", encoding="utf-8") as file:
        json.dump(record, file, indent=2, sort_keys=True)
        file.write("\n")
    return record


def compare_hashes(original, current):
    # Pseudocode: compare file paths, then compare hashes of matching paths.
    old_paths, new_paths = set(original), set(current)
    shared = old_paths & new_paths
    return {
        "added": sorted(new_paths - old_paths),
        "modified": sorted(p for p in shared if original[p] != current[p]),
        "deleted": sorted(old_paths - new_paths),
        "unchanged": sorted(p for p in shared if original[p] == current[p]),
    }


def verify_integrity(folder, baseline=BASELINE, report=REPORT):
    # Pseudocode: load the baseline, verify the folder, rescan, compare and report.
    folder = validate_locations(folder, baseline, report)
    with Path(baseline).open(encoding="utf-8") as file:
        record = json.load(file)
    if record["algorithm"] != "SHA-256" or record["folder"] != str(folder):
        raise ValueError("Baseline does not match this folder or hashing algorithm.")
    if not isinstance(record["files"], dict):
        raise ValueError("Invalid baseline file list.")
    changes = compare_hashes(record["files"], scan_folder(folder))
    lines = ["FILE INTEGRITY REPORT", f"Scan time (UTC): {timestamp()}",
             f"Baseline created (UTC): {record['created_utc']}", f"Folder: {folder}",
             "Algorithm: SHA-256", ""]
    for category, paths in changes.items():
        lines.append(f"{category.upper()} ({len(paths)})")
        lines.extend(f"  {path}" for path in paths)
        if not paths:
            lines.append("  None")
        lines.append("")
    total = sum(len(changes[k]) for k in ("added", "modified", "deleted"))
    lines.append(f"Total detected changes: {total}")
    lines.append("Changes require review; they do not establish malicious intent.")
    output = "\n".join(lines) + "\n"
    Path(report).write_text(output, encoding="utf-8")
    return changes, output


def main():
    # Pseudocode: select a folder, ask for action, run it, handle errors, repeat.
    print("PYTHON FILE INTEGRITY CHECKER")
    print(f"Default test folder: {DEFAULT_FOLDER}")
    selected = input("Enter a folder path, or press Enter for the default: ").strip()
    folder = Path(selected).expanduser() if selected else DEFAULT_FOLDER
    while True:
        print("\n1. Create baseline\n2. Check integrity\n3. Exit")
        choice = input("Select an option: ").strip()
        try:
            if choice == "1":
                record = create_baseline(folder)
                print(f"Baseline saved: {BASELINE}")
                print(f"Files recorded: {len(record['files'])}")
            elif choice == "2":
                _, output = verify_integrity(folder)
                print("\n" + output)
                print(f"Report saved: {REPORT}")
            elif choice == "3":
                print("Exiting file integrity checker.")
                break
            else:
                print("Please select 1, 2, or 3.")
        except (OSError, ValueError, KeyError, TypeError) as error:
            print(f"Unable to complete operation: {error}")


if __name__ == "__main__":
    main()
