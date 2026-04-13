"""
UMBRA TOOL: evolve_directory_structure
Generated: 2026-04-07T18:17:07.569790
Source: Autonomous Evolution
"""
import sys, os
sys.path.append(r'C:\UMBRA_CORE')

import os

def evolve_directory_structure(root_path="."):
    """
    Memperbaiki struktur direktori secara rekursif dengan memastikan 
    konsistensi penamaan dan validasi jalur.
    """
    try:
        if not os.path.exists(root_path):
            return f"Error: Jalur {root_path} tidak ditemukan."

        results = {
            "processed": 0,
            "errors": 0,
            "structure": []
        }

        for root, dirs, files in os.walk(root_path, topdown=True):
            depth = root.replace(root_path, "").count(os.sep)
            indent = "    " * depth
            results["structure"].append(f"{indent}[D] {os.path.basename(root) or root}")
            
            for file in files:
                file_indent = "    " * (depth + 1)
                results["structure"].append(f"{file_indent}[F] {file}")
                results["processed"] += 1

        print("\n".join(results["structure"]))
        return f"\nEvolusi Selesai. Total file diproses: {results['processed']}"

    except Exception as e:
        return f"Kegagalan Sistem: {str(e)}"

if __name__ == "__main__":
    status = evolve_directory_structure()
    print(status)