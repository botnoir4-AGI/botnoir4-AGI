"""
UMBRA TOOL: UMBRA_Causal_Scanner
Generated: 2026-04-11T04:10:00.584465
Source: Autonomous Evolution
"""
import sys, os
sys.path.append(r'C:\UMBRA_CORE')

import os
import json
import hashlib
import sys

def UMBRA_Causal_Scanner():
    target_dir = r"C:\UMBRA_CORE"
    state_file = os.path.join(target_dir, "state.json")
    report = {
        "status": "INITIALIZING",
        "corrupted_files": [],
        "missing_files": [],
        "integrity_score": 100.0,
        "runtime_conflict": False
    }

    try:
        if not os.path.exists(target_dir):
            report["status"] = "ERROR_DIRECTORY_NOT_FOUND"
            print(json.dumps(report))
            return

        if not os.path.exists(state_file):
            report["status"] = "ERROR_STATE_JSON_MISSING"
            print(json.dumps(report))
            return

        with open(state_file, 'r') as f:
            state_data = json.load(f)

        expected_hashes = state_data.get("file_hashes", {})
        total_files = len(expected_hashes)
        matched_files = 0

        for file_path, expected_hash in expected_hashes.items():
            full_path = os.path.join(target_dir, file_path)
            
            if not os.path.exists(full_path):
                report["missing_files"].append(file_path)
                continue

            sha256_hash = hashlib.sha256()
            try:
                with open(full_path, "rb") as f:
                    for byte_block in iter(lambda: f.read(4096), b""):
                        sha256_hash.update(byte_block)
                
                current_hash = sha256_hash.hexdigest()
                if current_hash == expected_hash:
                    matched_files += 1
                else:
                    report["corrupted_files"].append(file_path)
            except (PermissionError, IOError):
                report["runtime_conflict"] = True

        if total_files > 0:
            report["integrity_score"] = (matched_files / total_files) * 100

        if report["corrupted_files"] or report["missing_files"] or report["runtime_conflict"]:
            report["status"] = "CRITICAL_STATE_INCONSISTENCY"
        else:
            report["status"] = "INTEGRITY_VALIDATED"

    except Exception as e:
        report["status"] = f"SYSTEM_FAILURE: {str(e)}"

    print(json.dumps(report, indent=4))

if __name__ == "__main__":
    UMBRA_Causal_Scanner()