# Python File Integrity Checker

A local, on-demand integrity checker for a controlled test directory. Python 3.9+; no external packages.

## Run in PyCharm
1. Extract the ZIP and open the file_integrity_checker folder in PyCharm.
2. Select an installed Python 3 interpreter (3.9 or newer).
3. Open monitor.py and run it. Press Enter to use test_folder.
4. Choose 1 to create baseline.json outside test_folder.
5. Choose 2 to confirm no changes. Save a screenshot.
6. Inside test_folder, edit config.txt, delete notes.txt, and create new.txt. Do not change reference.txt.
7. Choose 2 again. Expect one added, one modified, one deleted and one unchanged file. Save a screenshot and inspect report.txt.
8. Choose 3 to exit.

Run automated tests from the PyCharm terminal with `python3 -m unittest -v` (or `python -m unittest -v` with the selected environment active).

## Notes
- The baseline is never automatically replaced. To deliberately create a fresh baseline, archive the existing baseline.json and report.txt and restore the desired clean sample files first.
- report.txt contains the latest completed scan; preserve copies if historical reports are needed.
- Symbolic links and nonregular files are skipped. The program checks content, not permissions, ownership, or timestamps. Renames appear as one added and one deleted path.
- Use a trusted baseline created before changes occur. Protect it from unauthorized edits. This is a teaching tool, not a tamper-proof or real-time monitoring system. It assumes files are not concurrently being changed during a scan.
- Test results on your own computer and capture your own screenshots for the final demonstration.
