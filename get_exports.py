#!/usr/bin/env python3
"""Extract export symbol names from a DLL.

Usage:
    python get_exports.py <path_to_dll> [output_file]

Example:
    python get_exports.py C:\\Windows\\System32\\winmm.dll winmm_exports.txt
"""

import sys
import os

def get_exports(dll_path):
    try:
        import pefile
    except ImportError:
        print("Error: pefile is required. Install with: pip install pefile")
        sys.exit(1)

    pe = pefile.PE(dll_path)
    if not hasattr(pe, "DIRECTORY_ENTRY_EXPORT"):
        print("No exports found in", dll_path)
        return []

    syms = []
    for exp in pe.DIRECTORY_ENTRY_EXPORT.symbols:
        if exp.name:
            syms.append(exp.name.decode("utf-8", "replace"))
    return syms

def main():
    if len(sys.argv) < 2:
        print("Usage: python get_exports.py <path_to_dll> [output_file]")
        print("Example: python get_exports.py C:\\Windows\\System32\\winmm.dll winmm_exports.txt")
        sys.exit(1)

    dll_path = sys.argv[1]
    if not os.path.isfile(dll_path):
        print("Error: file not found:", dll_path)
        sys.exit(1)

    syms = get_exports(dll_path)
    print(f"Found {len(syms)} exports in {dll_path}")

    if len(sys.argv) >= 3:
        out_path = sys.argv[2]
        with open(out_path, "w") as f:
            f.write("\n".join(syms) + "\n")
        print(f"Written to {out_path}")
    else:
        for s in syms:
            print(s)

if __name__ == "__main__":
    main()
EOF
echo "written"